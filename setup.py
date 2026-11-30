"""Builds the optional native module. Without a compiler the package installs as pure Python.

Set EXPATJSON_PURE=1 to skip the native module on purpose, or EXPATJSON_REQUIRE_NATIVE=1
(used when building wheels) to fail instead of silently falling back.
"""
import os
import sys

from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext

PURE = os.environ.get("EXPATJSON_PURE") == "1"
REQUIRE = os.environ.get("EXPATJSON_REQUIRE_NATIVE") == "1"
EXPAT = "third_party/expat/lib"


class OptionalBuild(build_ext):
    """C sources are compiled as C, the binding as C++17."""

    def build_extension(self, ext):
        compiler = self.compiler
        original = compiler.compile

        def compile_with_language(sources, *args, **kwargs):
            objects = []
            for source in sources:
                options = dict(kwargs)
                extra = list(options.get("extra_postargs") or [])
                if compiler.compiler_type == "msvc":
                    extra += ["/O2", "/utf-8", "/wd4996"] + (["/std:c++17"] if source.endswith(".cpp") else [])
                else:
                    extra += ["-O3", "-fvisibility=hidden"] if not source.endswith(".cpp") else \
                             ["-O3", "-std=c++17", "-fvisibility=hidden"]
                options["extra_postargs"] = extra
                objects += original([source], *args, **options)
            return objects

        compiler.compile = compile_with_language
        try:
            super().build_extension(ext)
        finally:
            compiler.compile = original


def extensions():
    if PURE:
        return []
    try:
        import pybind11
    except ImportError:
        if REQUIRE:
            raise
        return []
    sources = ["src/native/speedups.cpp", f"{EXPAT}/xmlparse.c", f"{EXPAT}/xmlrole.c", f"{EXPAT}/xmltok.c", f"{EXPAT}/xcs.c"]
    macros = [("XML_STATIC", "1")]
    libraries = []
    if sys.platform == "win32":
        sources.append(f"{EXPAT}/random_rand_s.c")
        macros.append(("_CRT_RAND_S", "1"))
    elif sys.platform == "darwin" or "bsd" in sys.platform:
        sources.append(f"{EXPAT}/random_arc4random_buf.c")
    else:
        sources += [f"{EXPAT}/random_dev_urandom.c", f"{EXPAT}/random_getrandom.c"]
    return [Extension("expatjson._speedups", sources,
                      include_dirs=[pybind11.get_include(), "src/native", EXPAT],
                      define_macros=macros, libraries=libraries, language="c++", optional=not REQUIRE)]


setup(ext_modules=extensions(), cmdclass={"build_ext": OptionalBuild})
