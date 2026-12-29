package ajstrick81.morphe.extension.primevideo.nativehook;

import android.util.Log;

/** Native features share the library, but are selected independently. */
@SuppressWarnings("unused")
public final class NativeHookLoader {

    private static final String TAG = "PVNativeHook";
    private static final String LIB = "pvhook"; // -> libpvhook.so in lib/<abi>/

    private NativeHookLoader() {}

    private static native void enable(int feature);

    public static void load() { start(1); }
    public static void loadAutoSkip() { start(2); }

    private static synchronized void start(int feature) {
        try {
            System.loadLibrary(LIB);
            enable(feature);
        } catch (LinkageError | SecurityException error) {
            Log.e(TAG, "Could not start Prime Video feature " + feature, error);
        }
    }
}
