#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from __future__ import annotations

from typing import Any, Callable, List, Optional

from extract_utils.fixups import fixups_type, fixups_user_type

lib_fixup_fn_type = Callable[[str, str], Optional[str]]
lib_fixups_user_type = fixups_user_type[lib_fixup_fn_type]
lib_fixups_type = fixups_type[lib_fixup_fn_type]


libs_clang_rt_ubsan = (
    'libclang_rt.ubsan_standalone-arm-android',
    'libclang_rt.ubsan_standalone-aarch64-android',
)


libs_proto_3_9_1 = ('libprotobuf-cpp-lite-3.9.1', 'libprotobuf-cpp-full-3.9.1')
libs_proto_4_25_8 = (
    'libprotobuf-cpp-lite-4.25.8',
    'libprotobuf-cpp-full-4.25.8',
)
libs_proto_6_33_5 = (
    'libprotobuf-cpp-lite-6.33.5',
    'libprotobuf-cpp-full-6.33.5',
)
libs_proto_6_33_5_absl20260526 = (
    'libprotobuf-cpp-lite-6.33.5-absl20260526',
    'libprotobuf-cpp-full-6.33.5-absl20260526',
)
libs_proto_21_12 = ('libprotobuf-cpp-lite-21.12', 'libprotobuf-cpp-full-21.12')
libs_proto_unversioned = ('libprotobuf-cpp-lite', 'libprotobuf-cpp-full')


def lib_fixup_remove(
    lib: str,
    *args: Any,
    **kwargs: Any,
):
    return ''


def lib_fixup_remove_arch_suffix(
    lib: str,
    *args: Any,
    **kwargs: Any,
):
    suffixes = ['-arm-android', '-aarch64-android']
    for suffix in suffixes:
        if lib.endswith(suffix):
            return lib[: -len(suffix)]

    assert False


def lib_fixup_vendorcompat(
    lib: str,
    partition: str,
    *args: Any,
    **kwargs: Any,
):
    return f'{lib}-vendorcompat' if partition in ['odm', 'vendor'] else lib


def lib_fixup_remove_proto_version_suffix(
    lib: str,
    *args: Any,
    **kwargs: Any,
):
    for unversioned_lib in libs_proto_unversioned:
        if lib.startswith(f'{unversioned_lib}-'):
            return unversioned_lib

    assert False


lib_fixups: lib_fixups_user_type = {
    libs_clang_rt_ubsan: lib_fixup_remove_arch_suffix,
    libs_proto_3_9_1: lib_fixup_vendorcompat,
    libs_proto_4_25_8: lib_fixup_vendorcompat,
    libs_proto_6_33_5: lib_fixup_remove_proto_version_suffix,
    libs_proto_6_33_5_absl20260526: lib_fixup_remove_proto_version_suffix,
    libs_proto_21_12: lib_fixup_vendorcompat,
    libs_proto_unversioned: lib_fixup_vendorcompat,
}


def run_lib_fixup(
    fixups: Optional[lib_fixups_type], lib: str, partition: str
) -> str:
    if fixups is None:
        return lib

    lib_fixup_fn = fixups.get(lib)
    if lib_fixup_fn is None:
        return lib

    fixed_up_lib = lib_fixup_fn(lib, partition)
    if fixed_up_lib is None:
        return lib

    return fixed_up_lib


def run_libs_fixup(
    fixups: lib_fixups_type,
    libs: Optional[List[str]],
    partition: str,
):
    if libs is None:
        return None

    if not fixups:
        return libs

    fixed_libs: List[str] = []
    for lib in libs:
        fixed_lib = run_lib_fixup(fixups, lib, partition)
        if fixed_lib == '':
            continue

        fixed_libs.append(fixed_lib)

    return fixed_libs
