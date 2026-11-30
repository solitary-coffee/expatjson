/* Minimal configuration for the bundled Expat (static, built into the extension). */
#ifndef EXPATJSON_EXPAT_CONFIG_H
#define EXPATJSON_EXPAT_CONFIG_H

#define XML_GE 1
#define XML_DTD 1
#define XML_NS 1
#define XML_CONTEXT_BYTES 1024

#if defined(__BYTE_ORDER__) && (__BYTE_ORDER__ == __ORDER_BIG_ENDIAN__)
#  define BYTEORDER 4321
#  define WORDS_BIGENDIAN 1
#else
#  define BYTEORDER 1234
#endif

/* Entropy source for hash randomisation. Windows uses rand_s (see setup.py). */
#if !defined(_WIN32)
#  if defined(__APPLE__) || defined(__FreeBSD__) || defined(__OpenBSD__) || defined(__NetBSD__)
#    define HAVE_ARC4RANDOM_BUF 1
#  else
#    define XML_DEV_URANDOM 1
#    if defined(__linux__)
#      define HAVE_SYSCALL_GETRANDOM 1
#    endif
#  endif
#  define HAVE_UNISTD_H 1
#  define HAVE_FCNTL_H 1
#  define HAVE_SYS_TYPES_H 1
#endif

#endif
