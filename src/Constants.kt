package ajstrick81.morphe.patches.primevideo.shared

import app.morphe.patcher.patch.ApkFileType
import app.morphe.patcher.patch.AppTarget
import app.morphe.patcher.patch.Compatibility
import app.morphe.patcher.patch.FormFactor

internal object Constants {
    private val existingTarget = AppTarget("6.24.13+v16.0.1.93-allAbis")
    private val newTarget = AppTarget("6.24.15+v16.0.1.422-allAbis", isExperimental = true)

    val COMPATIBILITY = primeVideo(listOf(existingTarget, newTarget))
    val LIVE_SLATE_COMPATIBILITY = primeVideo(listOf(newTarget))

    private fun primeVideo(targets: List<AppTarget>) = Compatibility(
        packageName = "com.amazon.amazonvideo.livingroom",
        name = "Prime Video",
        description = "Prime Video for Android TV",
        apkFileType = ApkFileType.APKM,
        appIconColor = 0x1399FF,
        formFactor = FormFactor.TV,
        targets = targets,
    )
}
