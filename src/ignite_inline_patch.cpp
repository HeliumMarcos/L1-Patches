// Derived from the GPLv3 Prime Video hook in ajstrick81/morphe-androidtv-patches v1.64.0.
// The upstream locator identifies the mid-roll parser in the loaded ELF on both ABIs.

#include "ignite_inline_patch.h"

#include "adbreak_locate.h"

#include <android/log.h>
#include <cstdint>
#include <cstring>
#include <link.h>
#include <sys/mman.h>
#include <unistd.h>

namespace pvinline {
namespace {

constexpr char kTag[] = "PVNativeHook";

#if defined(__arm__) || defined(__aarch64__)
#if defined(__arm__)
constexpr auto kArch = pvlocate::Arch::Thumb;
constexpr uint8_t kStub[] = {0x00, 0x21, 0x01, 0x70, 0x70, 0x47};
#else
constexpr auto kArch = pvlocate::Arch::A64;
constexpr uint8_t kStub[] = {0x1f, 0x00, 0x00, 0x39, 0xc0, 0x03, 0x5f, 0xd6};
#endif

struct LoadedLibrary {
    bool found;
    pvlocate::Seg segments[8];
    size_t count;
};

int collect_segments(dl_phdr_info* info, size_t, void* data) {
    if (!info->dlpi_name) return 0;
    const char* slash = std::strrchr(info->dlpi_name, '/');
    const char* name = slash ? slash + 1 : info->dlpi_name;
    if (std::strcmp(name, "libignite.so") != 0) return 0;

    auto& library = *static_cast<LoadedLibrary*>(data);
    library.found = true;
    for (int i = 0; i < info->dlpi_phnum && library.count < 8; ++i) {
        const auto& header = info->dlpi_phdr[i];
        if (header.p_type != PT_LOAD || !(header.p_flags & PF_R) || !header.p_filesz) continue;

        // Restrict scans to the file-backed bytes of readable segments.
        library.segments[library.count++] = {
            static_cast<uint64_t>(header.p_vaddr),
            reinterpret_cast<const uint8_t*>(info->dlpi_addr + header.p_vaddr),
            static_cast<size_t>(header.p_filesz),
            (header.p_flags & PF_X) != 0,
        };
    }
    return 1;
}

const uint8_t* executable_target(const LoadedLibrary& library, uint64_t address) {
    for (size_t i = 0; i < library.count; ++i) {
        const auto& segment = library.segments[i];
        if (!segment.exec || address < segment.vaddr || segment.size < sizeof(kStub)) continue;
        const auto offset = address - segment.vaddr;
        if (offset <= segment.size - sizeof(kStub)) return segment.data + offset;
    }
    return nullptr;
}

bool write_stub(const uint8_t* target) {
    const long page_size = sysconf(_SC_PAGESIZE);
    if (page_size <= 0) {
        __android_log_print(ANDROID_LOG_ERROR, kTag, "inline: page size unavailable");
        return false;
    }

    const auto address = reinterpret_cast<uintptr_t>(target);
    const auto first = address - address % page_size;
    const auto end = address + sizeof(kStub) - 1;
    const auto span = end - end % page_size - first + page_size;
    auto* page = reinterpret_cast<void*>(first);
    if (mprotect(page, span, PROT_READ | PROT_WRITE | PROT_EXEC) != 0) {
        __android_log_print(ANDROID_LOG_ERROR, kTag, "inline: could not make code writable");
        return false;
    }

    auto* bytes = reinterpret_cast<char*>(address);
    std::memcpy(bytes, kStub, sizeof(kStub));
    __builtin___clear_cache(bytes, bytes + sizeof(kStub));

    if (mprotect(page, span, PROT_READ | PROT_EXEC) != 0) {
        __android_log_print(ANDROID_LOG_ERROR, kTag, "inline: could not restore code permissions");
        return false;
    }
    return true;
}

// apply_adbreak_patch() is called by the native hook worker. Retry only until
// libignite is loaded. A missing or ambiguous parser is final for that process.
enum class State { Waiting, Applied, Skipped };
State state = State::Waiting;
#endif

}  // namespace

bool apply_adbreak_patch() {
#if defined(__arm__) || defined(__aarch64__)
    if (state != State::Waiting) return state == State::Applied;

    LoadedLibrary library{};
    dl_iterate_phdr(collect_segments, &library);
    if (!library.found) return false;

    state = State::Skipped;
    const auto result = pvlocate::find_adbreak_parser(library.segments, library.count, kArch);
    const auto* target = result.parser ? executable_target(library, result.parser) : nullptr;
    if (!target) {
        __android_log_print(ANDROID_LOG_WARN, kTag,
                            "inline: parser skipped (strings=%d refs=%d candidates=%d)",
                            result.strings, result.refs, result.candidates);
        return false;
    }
    if (!write_stub(target)) return false;

    state = State::Applied;
    __android_log_print(ANDROID_LOG_INFO, kTag, "inline: chapteringAdBreak parser located and patched");
    return true;
#else
    return false;
#endif
}

}  // namespace pvinline
