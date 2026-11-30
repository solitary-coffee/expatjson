// Optional native accelerator for expatjson (pybind11 + bundled Expat).
// Produces exactly the same result and error information as the pure Python parser.
// It never makes network requests, resolves entities or reads files.
#include <pybind11/pybind11.h>
#include <expat.h>

#include <exception>
#include <limits>
#include <memory>
#include <new>
#include <string>
#include <unordered_map>
#include <vector>

namespace py = pybind11;

namespace {

// Raised into Python as _speedups.ParseFailure(kind, expat_code, line, column, byte_offset)
PyObject* parse_failure = nullptr;

struct Frame {
    std::string name;
    py::dict fields;
    std::string text;
    explicit Frame(const char* n) : name(n) {}
};

struct Handler {
    XML_Parser parser = nullptr;
    std::vector<Frame> stack;
    std::unordered_map<std::string, py::str> attribute_keys;
    std::unordered_map<std::string, py::str> tag_keys;
    py::object result = py::none();
    std::exception_ptr callback_error;
    const char* refused = nullptr;  // "depth" or "forbidden"
    long long refused_line = 0, refused_column = 0, refused_byte = 0;
    size_t max_depth = 0;

    void refuse(const char* kind) {
        if (refused) return;
        refused = kind;
        refused_line = static_cast<long long>(XML_GetCurrentLineNumber(parser));
        refused_column = static_cast<long long>(XML_GetCurrentColumnNumber(parser));
        refused_byte = static_cast<long long>(XML_GetCurrentByteIndex(parser));
        XML_StopParser(parser, XML_FALSE);
    }
    py::str tag_key(const std::string& k) {
        auto it = tag_keys.find(k);
        if (it != tag_keys.end()) return it->second;
        py::str key(k);
        tag_keys.emplace(k, key);
        return key;
    }
    py::str attribute_key(const char* k) {
        auto it = attribute_keys.find(k);
        if (it != attribute_keys.end()) return it->second;
        py::str key(std::string("@") + k);
        attribute_keys.emplace(k, key);
        return key;
    }
    void begin(const char* name, const char** attributes) {
        if (stack.size() >= max_depth) {
            refuse("depth");
            return;
        }
        stack.emplace_back(name);
        Frame& top = stack.back();
        for (size_t i = 0; attributes[i] != nullptr; i += 2)
            top.fields[attribute_key(attributes[i])] = py::str(attributes[i + 1]);
    }
    void characters(const char* data, int length) {
        if (length && !stack.empty()) stack.back().text.append(data, static_cast<size_t>(length));
    }
    void finish() {
        if (refused || stack.empty()) return;
        Frame top = std::move(stack.back());
        stack.pop_back();
        // str.strip() semantics (Unicode whitespace) so results match the Python parser
        py::object trimmed = top.text.empty() ? py::object(py::str(""))
                                              : py::object(py::str(top.text).attr("strip")());
        const bool has_text = PyUnicode_GetLength(trimmed.ptr()) > 0;
        py::object value;
        if (PyDict_Size(top.fields.ptr()) == 0) {
            value = has_text ? trimmed : py::object(py::none());
        } else {
            if (has_text) top.fields["#text"] = trimmed;
            value = std::move(top.fields);
        }
        if (stack.empty()) {
            py::dict root;
            root[tag_key(top.name)] = value;
            result = std::move(root);
            return;
        }
        py::dict& siblings = stack.back().fields;
        py::str key = tag_key(top.name);
        if (!siblings.contains(key)) {
            siblings[key] = value;
            return;
        }
        py::object previous = siblings[key];
        if (PyList_Check(previous.ptr())) {
            py::reinterpret_borrow<py::list>(previous).append(value);
        } else {
            py::list values;
            values.append(previous);
            values.append(value);
            siblings[key] = values;
        }
    }
    template <class F>
    void guard(F&& callback) {
        if (callback_error) return;
        try {
            callback();
        } catch (...) {
            callback_error = std::current_exception();
            XML_StopParser(parser, XML_FALSE);
        }
    }
};

void XMLCALL on_start(void* p, const XML_Char* name, const XML_Char** attributes) {
    auto* h = static_cast<Handler*>(p);
    h->guard([&] { h->begin(name, attributes); });
}
void XMLCALL on_end(void* p, const XML_Char*) {
    auto* h = static_cast<Handler*>(p);
    h->guard([&] { h->finish(); });
}
void XMLCALL on_text(void* p, const XML_Char* data, int length) {
    auto* h = static_cast<Handler*>(p);
    h->guard([&] { h->characters(data, length); });
}
void XMLCALL on_doctype(void* p, const XML_Char*, const XML_Char*, const XML_Char*, int) {
    static_cast<Handler*>(p)->refuse("forbidden");
}
void XMLCALL on_entity(void* p, const XML_Char*, int, const XML_Char*, int, const XML_Char*, const XML_Char*,
                       const XML_Char*, const XML_Char*) {
    static_cast<Handler*>(p)->refuse("forbidden");
}

[[noreturn]] void fail(const char* kind, int code, long long line, long long column, long long byte) {
    py::tuple args = py::make_tuple(kind, code, line, column, byte);
    PyErr_SetObject(parse_failure, args.ptr());
    throw py::error_already_set();
}

py::object parse(py::bytes input, bool utf8, size_t max_depth) {
    char* data = nullptr;
    Py_ssize_t size = 0;
    if (PyBytes_AsStringAndSize(input.ptr(), &data, &size) != 0) throw py::error_already_set();
    if (size > static_cast<Py_ssize_t>(std::numeric_limits<int>::max())) fail("size", 0, 0, 0, 0);

    Handler handler;
    handler.max_depth = max_depth;
    handler.stack.reserve(64);
    using Parser = std::unique_ptr<std::remove_pointer<XML_Parser>::type, decltype(&XML_ParserFree)>;
    Parser parser(XML_ParserCreate(utf8 ? "utf-8" : nullptr), &XML_ParserFree);
    if (!parser) throw std::bad_alloc();
    handler.parser = parser.get();
    XML_SetUserData(handler.parser, &handler);
    XML_SetElementHandler(handler.parser, on_start, on_end);
    XML_SetCharacterDataHandler(handler.parser, on_text);
    XML_SetStartDoctypeDeclHandler(handler.parser, on_doctype);
    XML_SetEntityDeclHandler(handler.parser, on_entity);

    // The GIL stays held: the callbacks allocate Python objects.
    const XML_Status status = XML_Parse(handler.parser, data, static_cast<int>(size), XML_TRUE);
    if (handler.callback_error) std::rethrow_exception(handler.callback_error);
    if (handler.refused)
        fail(handler.refused, 0, handler.refused_line, handler.refused_column, handler.refused_byte);
    if (status == XML_STATUS_ERROR)
        fail("expat", static_cast<int>(XML_GetErrorCode(handler.parser)),
             static_cast<long long>(XML_GetCurrentLineNumber(handler.parser)),
             static_cast<long long>(XML_GetCurrentColumnNumber(handler.parser)),
             static_cast<long long>(XML_GetCurrentByteIndex(handler.parser)));
    return handler.result;
}

}  // namespace

PYBIND11_MODULE(_speedups, m) {
    m.doc() = "Native accelerator for expatjson";
    parse_failure = PyErr_NewException("expatjson._speedups.ParseFailure", PyExc_ValueError, nullptr);
    if (!parse_failure) throw py::error_already_set();
    m.add_object("ParseFailure", py::reinterpret_borrow<py::object>(parse_failure));
    m.attr("expat_version") = XML_ExpatVersion();
    m.def("parse", &parse, py::arg("data"), py::arg("utf8"), py::arg("max_depth"));
}
