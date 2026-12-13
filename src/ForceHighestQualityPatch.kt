package semicoloncolonel.mobilestream.patches.primevideotv.misc

import app.morphe.patcher.extensions.InstructionExtensions.addInstructions
import app.morphe.patcher.patch.PatchException
import app.morphe.patcher.patch.bytecodePatch
import ajstrick81.morphe.patches.primevideo.shared.Constants

// ─────────────────────────────────────────────────────────────────────────────
// Force highest quality (OPT-IN, default OFF, experimental).
//
// Prime Video picks the video rendition from what the device reports it can
// decode. The media pipeline queries each codec and resolution through the
// native device layer and gets back a CodecQueryResult(isSupported,
// isHardwareAccelerated, isSmooth); a rendition whose query is not supported or
// not smooth is dropped, so the app can settle below the panel's real
// capability. The three fields are forced true in the result's constructor, so
// every queried rendition is reported as fully decodable.
//
// EXPERIMENTAL: on a device that genuinely cannot decode the top rendition
// (for example a 1080p box asked to play 4K), forcing isSupported true can make
// playback stutter or fail. Intended for a capable 4K/HDR device.
//
// The class name is public API (not renamed per build), so it is matched by
// descriptor.
// ─────────────────────────────────────────────────────────────────────────────

private const val CODEC_QUERY_RESULT =
    "Lcom/amazon/avod/mpb/api/query/CodecQueryResult;"

@Suppress("unused")
val forceHighestQualityPatch = bytecodePatch(
    name = "Force highest quality",
    description = "Reports all queried codecs and resolutions as supported. Experimental: " +
        "playback can stutter or fail when the device cannot decode the selected stream.",
    default = false,
) {
    category("Video")
    compatibleWith(Constants.COMPATIBILITY)

    execute {
        val result = mutableClassDefByOrNull(CODEC_QUERY_RESULT)
            ?: throw PatchException("CodecQueryResult not found")
        val constructor = result.methods.singleOrNull { method ->
            method.name == "<init>" &&
                method.parameterTypes.map { it.toString() } == listOf("Z", "Z", "Z") &&
                method.implementation != null
        } ?: throw PatchException("CodecQueryResult(ZZZ) constructor not found")

        // The final three registers hold the boolean arguments. The receiver
        // is immediately before them and must stay intact for the super call.
        val registerCount = constructor.implementation!!.registerCount
        val instructions = (registerCount - 3 until registerCount).joinToString("\n") { register ->
            "const/16 v$register, 0x1"
        }
        constructor.addInstructions(0, instructions)
    }
}
