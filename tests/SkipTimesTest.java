package semicoloncolonel.mobilestream.extension.primevideotv;

import org.json.JSONException;
import org.json.JSONObject;

public final class SkipTimesTest {
    public static void main(String[] args) throws Exception {
        String payload = "{'payloads':[{'contentInfos':{"
                + "'1':{'titleId':'A','transitionTimecodes':{'skipElements':["
                + "{'elementType':'RECAP','startTimecodeMs':0,'endTimecodeMs':3000},"
                + "{'elementType':'INTRO','startTimecodeMs':3000,'endTimecodeMs':4500},"
                + "{'elementType':'INTRO','startTimecodeMs':7000,'endTimecodeMs':6000},"
                + "{'elementType':'CREDITS','startTimecodeMs':7500}]}},"
                + "'2':{'titleId':'B','transitionTimecodes':{'skipElements':[]}}}}]}";
        var titles = SkipTimes.parse(new JSONObject().put("payload", payload.replace((char)39, '"')).toString());
        var parts = titles.get("A");
        assert parts.size() == 2 && titles.get("B").isEmpty();
        assert SkipTimes.at(parts, -1) == null;
        assert SkipTimes.at(parts, 0).recap;
        assert SkipTimes.at(parts, 2999).sameAs(parts.get(0));
        assert !SkipTimes.at(parts, 3000).recap;
        assert SkipTimes.at(parts, 4499).end == 4500;
        assert SkipTimes.at(parts, 4500) == null;
        try {
            SkipTimes.parse("{}");
            throw new AssertionError("Missing timeline accepted");
        } catch (JSONException expected) {
            System.out.println("PASS Auto-skip: boundaries, invalid segments, credits, multiple titles and missing timeline");
        }
    }
}
