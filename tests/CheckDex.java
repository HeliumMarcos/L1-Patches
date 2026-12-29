import com.android.tools.smali.dexlib2.DexFileFactory;
import com.android.tools.smali.dexlib2.Opcodes;
import com.android.tools.smali.dexlib2.iface.instruction.NarrowLiteralInstruction;
import com.android.tools.smali.dexlib2.iface.instruction.ReferenceInstruction;
import com.android.tools.smali.dexlib2.iface.reference.MethodReference;
import java.io.File;
import java.util.HashSet;

public class CheckDex {
    public static void main(String[] args) throws Exception {
        var dex = DexFileFactory.loadDexContainer(new File(args[0]), Opcodes.getDefault());
        var calls = new HashSet<String>();
        var switches = new HashSet<String>();
        for (var entry : dex.getDexEntryNames()) {
            for (var cls : dex.getEntry(entry).getDexFile().getClasses()) {
                for (var method : cls.getMethods()) {
                    var impl = method.getImplementation();
                    if (impl == null) continue;
                    if (cls.getType().endsWith("/AutoSkipper;") &&
                            (method.getName().equals("skipRecaps") || method.getName().equals("skipIntros"))) {
                        var first = (NarrowLiteralInstruction) impl.getInstructions().iterator().next();
                        switches.add(method.getName() + first.getNarrowLiteral());
                    }
                    for (var ins : impl.getInstructions()) {
                        if (!(ins instanceof ReferenceInstruction)) continue;
                        var ref = ((ReferenceInstruction) ins).getReference();
                        if (!(ref instanceof MethodReference)) continue;
                        var target = (MethodReference) ref;
                        String type = target.getDefiningClass();
                        if (type.endsWith("/AutoSkipper;") || type.endsWith("/NativeHookLoader;") ||
                                type.endsWith("/PrimeVideoLiveSlateHelper;")) calls.add(target.getName());
                    }
                }
            }
        }
        boolean auto = !args[1].equals("off"), live = args[2].equals("live");
        if (auto != calls.contains("onPlaybackState") || auto != calls.contains("loadAutoSkip") ||
                calls.contains("load") != args[3].equals("ads") ||
                live != calls.contains("onFrame") || live != calls.contains("onInput"))
            throw new AssertionError(calls);
        if (auto && (!switches.contains("skipIntros" + args[1].charAt(0)) ||
                     !switches.contains("skipRecaps" + args[1].charAt(1)))) throw new AssertionError(switches);
        System.out.println("PASS DEX " + args[0] + " " + switches);
    }
}
