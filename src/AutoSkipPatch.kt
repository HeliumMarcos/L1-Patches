// Adapted from semicoloncolonel/tv-stream-patches 8207989 (GPL-3.0).
package semicoloncolonel.mobilestream.patches.primevideotv.misc

import app.morphe.patcher.Fingerprint
import app.morphe.patcher.extensions.InstructionExtensions.addInstructions
import app.morphe.patcher.patch.PatchException
import app.morphe.patcher.patch.booleanOption
import app.morphe.patcher.patch.bytecodePatch
import com.android.tools.smali.dexlib2.iface.instruction.FiveRegisterInstruction
import com.android.tools.smali.dexlib2.iface.instruction.ReferenceInstruction
import com.android.tools.smali.dexlib2.iface.reference.MethodReference
import ajstrick81.morphe.patches.primevideo.nativehook.ApplicationOnCreateFingerprint
import ajstrick81.morphe.patches.primevideo.nativehook.bundleNativeHookPatch
import ajstrick81.morphe.patches.primevideo.misc.extension.primeVideoExtensionPatch
import ajstrick81.morphe.patches.primevideo.shared.Constants
import com.android.tools.smali.dexlib2.iface.instruction.RegisterRangeInstruction

// The Skip Intro and Skip Recap buttons are drawn by an interface that the app
// downloads at runtime, so there is no button in the dex to press. The times
// behind them are reachable: the player reports them in a message that
// libpvhook.so keeps as it passes through libignite. The app also publishes its
// position through an Android media session, which accepts a seek. AutoSkipper
// gets the session at MediaSession.setPlaybackState, follows the position, and seeks to
// the end of a chosen part when the position enters it.

private const val SKIPPER = "Lsemicoloncolonel/mobilestream/extension/primevideotv/AutoSkipper;"
private const val SESSION = "Landroid/media/session/MediaSession;"
private const val STATE = "Landroid/media/session/PlaybackState;"

private fun switchFingerprint(name: String) = Fingerprint(
    definingClass = SKIPPER,
    name = name,
    returnType = "Z",
)

private fun MethodReference.isSetPlaybackState() =
    definingClass == SESSION && name == "setPlaybackState" &&
        parameterTypes.singleOrNull()?.toString() == STATE && returnType == "V"

@Suppress("unused")
val autoSkipPatch = bytecodePatch(
    name = "Auto-skip",
    description = "Experimental. Skips recaps and intros for you. Choose which in its options.",
    default = false,
) {
    category("Playback")
    compatibleWith(Constants.COMPATIBILITY)

    dependsOn(bundleNativeHookPatch, primeVideoExtensionPatch)

    val intros by booleanOption(
        key = "skipIntros",
        default = true,
        title = "Skip intros",
        description = "Experimental. Skips a show's opening titles.",
        required = true,
    )
    val recaps by booleanOption(
        key = "skipRecaps",
        default = true,
        title = "Skip recaps",
        description = "Experimental. Skips the recap of earlier episodes.",
        required = true,
    )

    execute {
        val callers = mutableListOf<String>()
        classDefForEach { classDef ->
            if (classDef.methods.any { method ->
                    method.implementation?.instructions?.any {
                        ((it as? ReferenceInstruction)?.reference as? MethodReference)?.isSetPlaybackState() == true
                    } == true
                }
            ) {
                callers += classDef.type
            }
        }

        var hooked = 0
        callers.forEach { type ->
            mutableClassDefBy(type).methods.forEach methods@{ method ->
                val instructions = method.implementation?.instructions?.toList() ?: return@methods
                // Backwards, so an insertion does not move the calls still to do.
                instructions.withIndex().reversed().forEach calls@{ (index, instruction) ->
                    val reference = (instruction as? ReferenceInstruction)?.reference as? MethodReference
                    if (reference?.isSetPlaybackState() != true) return@calls
                    val invoke = when (instruction) {
                        is FiveRegisterInstruction ->
                            "invoke-static { v${instruction.registerC}, v${instruction.registerD} }"
                        is RegisterRangeInstruction ->
                            "invoke-static/range { v${instruction.startRegister} .. v${instruction.startRegister + 1} }"
                        else -> throw PatchException("Unexpected MediaSession invoke")
                    }
                    method.addInstructions(index, "$invoke, $SKIPPER->onPlaybackState($SESSION$STATE)V")
                    hooked++
                }
            }
        }
        if (hooked == 0) throw PatchException("The app does not publish its playback position")

        mapOf("skipIntros" to intros, "skipRecaps" to recaps).forEach { (name, on) ->
            switchFingerprint(name).method.addInstructions(
                0, "const/4 v0, ${if (on == true) "0x1" else "0x0"}\nreturn v0",
            )
        }
        ApplicationOnCreateFingerprint.method.addInstructions(
            0, "invoke-static {}, Lajstrick81/morphe/extension/primevideo/nativehook/NativeHookLoader;->loadAutoSkip()V",
        )
    }
}
