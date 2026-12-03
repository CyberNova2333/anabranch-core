// SPDX-License-Identifier: AGPL-3.0-only
// Anabranch Core: see LICENSE and LICENSE-ADDITIONAL_TERMS-zh-CN.md (English reference available).
import io.anabranch.ChunkRef;
import io.anabranch.Policy;
import io.anabranch.Source;
import io.anabranch.Stats;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Desktop build fixture. Calls the unchanged Java policies; never creates an Engine. */
public final class PolicyReplay {
    private static final long MIB = 1024L * 1024L;
    private static final List<Source> SOURCES = Arrays.asList(source("A", 3), source("B", 2), source("C", 1));

    private static Source source(String id, int weight) {
        return new Source(id, weight, 0, true, key -> {
            throw new AssertionError("Replay fixtures must not resolve a URL");
        });
    }

    private static final class SampleStats implements Stats {
        final double[] ema;
        final int[] flight = {0, 0, 0};
        final int[] failures = {0, 0, 0};
        final boolean[] disabled = {false, false, false};
        SampleStats(double a, double b, double c) { ema = new double[] {a, b, c}; }
        private int index(Source s) { return SOURCES.indexOf(s); }
        public double emaBytesPerSec(Source s) { return ema[index(s)]; }
        public int consecutiveFailures(Source s) { return failures[index(s)]; }
        public int inFlight(Source s) { return flight[index(s)]; }
        public long lastSuccessAtMillis(Source s) { return 0; }
        public boolean isDisabled(Source s) { return disabled[index(s)]; }
    }

    private static Map<String, Object> obj(Object... pairs) {
        Map<String, Object> result = new LinkedHashMap<String, Object>();
        for (int i = 0; i < pairs.length; i += 2) result.put((String) pairs[i], pairs[i + 1]);
        return result;
    }
    private static Map<String, Object> text(String zh, String en) { return obj("zh", zh, "en", en); }

    private static List<Object> inputs(SampleStats stats, List<Source> candidates) {
        List<Object> result = new ArrayList<Object>();
        for (Source s : SOURCES) result.add(obj(
            "id", s.id, "weight", s.weight, "emaBytesPerSec", stats.emaBytesPerSec(s),
            "inFlight", stats.inFlight(s), "consecutiveFailures", stats.consecutiveFailures(s),
            "disabled", stats.isDisabled(s), "candidate", candidates.contains(s)));
        return result;
    }
    private static Map<String, Object> chunk(int index) {
        ChunkRef ref = new ChunkRef(index, index * MIB, (index + 1) * MIB - 1);
        return obj("index", ref.index, "start", ref.start, "endInclusive", ref.endInclusive);
    }

    private static Map<String, Object> pick(Policy policy, SampleStats stats, List<Source> candidates,
                                            int index, String policyId, boolean cold) {
        List<Object> snapshot = inputs(stats, candidates);
        Source selected = policy.pick(candidates, stats, new ChunkRef(index, index * MIB, (index + 1) * MIB - 1));
        if (!candidates.contains(selected)) throw new AssertionError("Policy returned a non-candidate");
        String zh = "实际 Java pick 返回镜像 " + selected.id + "。";
        String en = "The Java pick call returned mirror " + selected.id + ".";
        if ("weighted".equals(policyId)) {
            zh += "此策略按 3:2:1 权重轮询，不读取速度或在途数；这是第 " + (index + 1) + " 次调用。";
            en += "This policy rotates by 3:2:1 weights, without reading speed or in-flight counts; call " + (index + 1) + ".";
        } else if (cold) {
            zh += "EMA 为 0 时以权重 × 1 MiB/s 作为冷启动估值，再除以 1 + 在途数；同分时保留候选列表中的先者。";
            en += "With zero EMA, weight × 1 MiB/s supplies the cold-start estimate, divided by 1 + in-flight count. Ties retain the earlier candidate.";
        } else {
            zh += "使用样例 EMA / (1 + 在途数) 评分；数值是固定输入，不是本页测速。";
            en += "Selection uses sample EMA / (1 + in-flight count). These values are fixed inputs, not measurements made by this page.";
        }
        return obj("operation", "pick", "chunk", chunk(index), "inputs", snapshot,
            "output", obj("source", selected.id), "reason", text(zh, en),
            "nextInput", text("下一步样例把选中源的在途数加一；没有真实传输完成事件。",
                "For the next fixture, the selected source's in-flight count increases by one; no real transfer completes."));
    }

    private static List<Object> selection(String policyId, boolean cold) {
        Policy policy = "weighted".equals(policyId) ? Policy.weighted() : Policy.fastestFirst();
        SampleStats stats = cold ? new SampleStats(0, 0, 0) : new SampleStats(8 * MIB, 6 * MIB, 3 * MIB);
        List<Object> result = new ArrayList<Object>();
        for (int i = 0; i < 6; i++) {
            Map<String, Object> frame = pick(policy, stats, SOURCES, i, policyId, cold);
            result.add(frame);
            @SuppressWarnings("unchecked") Map<String, Object> output = (Map<String, Object>) frame.get("output");
            for (int s = 0; s < SOURCES.size(); s++) if (SOURCES.get(s).id.equals(output.get("source"))) stats.flight[s]++;
        }
        return result;
    }

    private static List<Object> failure(String policyId) {
        Policy policy = "weighted".equals(policyId) ? Policy.weighted() : Policy.fastestFirst();
        SampleStats stats = new SampleStats(8 * MIB, 6 * MIB, 3 * MIB);
        List<Object> result = new ArrayList<Object>();
        for (int attempt = 1; attempt <= 3; attempt++) {
            stats.failures[0] = attempt;
            Policy.Decision decision = policy.onFailure(SOURCES.get(0), new ChunkRef(0, 0, MIB - 1),
                new IllegalStateException("Original fixed sample failure"), attempt, stats);
            result.add(obj("operation", "failure", "chunk", chunk(0), "attempt", attempt,
                "inputs", inputs(stats, SOURCES), "output", obj("source", "A", "decision", decision.name()),
                "reason", text("实际 Java onFailure 返回 " + decision.name() + "。这是相互独立的固定失败输入；连续失败达到 3 次优先返回禁用，否则第 1 次原地重试，后续切源。",
                    "The Java onFailure call returned " + decision.name() + ". These are separate fixed failure inputs: 3 consecutive failures take precedence and disable the source; otherwise attempt 1 retries and later attempts switch."),
                "nextInput", text("本页不执行重试、退避或下载；下一张记录会明确列出新的输入。",
                    "This page does not retry, back off, or download. The next record explicitly lists its new inputs.")));
        }
        stats.disabled[0] = true;
        List<Source> remaining = Arrays.asList(SOURCES.get(1), SOURCES.get(2));
        Source chosen = policy.pick(remaining, stats, new ChunkRef(1, MIB, 2 * MIB - 1));
        result.add(obj("operation", "pick", "chunk", chunk(1), "inputs", inputs(stats, remaining),
            "output", obj("source", chosen.id),
            "reason", text("样例调用方显式移除 A 后，实际 Java pick 返回镜像 " + chosen.id + "。Policy 本身不修改 Stats，也不替调用方过滤禁用源。",
                "After the fixture caller explicitly removes A, Java pick returns mirror " + chosen.id + ". Policy neither mutates Stats nor filters disabled sources for its caller."),
            "nextInput", text("此场景结束；没有创建 Engine、文件或网络连接。",
                "End of this scenario. No Engine, file, or network connection was created.")));
        return result;
    }

    private static Map<String, Object> scenario(String id, String zh, String en, String zhBody, String enBody, boolean cold) {
        return obj("id", id, "name", text(zh, en), "description", text(zhBody, enBody),
            "runs", obj("fastestFirst", selection("fastestFirst", cold), "weighted", selection("weighted", cold)));
    }

    public static void main(String[] args) {
        List<Object> scenarios = new ArrayList<Object>();
        scenarios.add(scenario("cold-start", "冷启动权重", "Cold-start weights",
            "三个镜像还没有速度记录。比较权重回退和加权轮询如何分配六次选源。",
            "Three mirrors have no speed history. Compare the weight fallback with weighted rotation across six selections.", true));
        scenarios.add(scenario("sample-speed", "已有速度样例", "Sample speed history",
            "固定 EMA 为 8、6、3 MiB/s。逐步增加在途数，观察最快源为什么会让出下一块。",
            "Fixed EMAs are 8, 6, and 3 MiB/s. Increasing in-flight counts shows why a faster source can yield the next chunk.", false));
        scenarios.add(obj("id", "failure-decisions", "name", text("失败处置", "Failure decisions"),
            "description", text("三个独立失败输入展示重试、切源与禁用；最后由样例调用方明确过滤禁用源。",
                "Three independent failure inputs show retry, switch, and disable decisions; the fixture caller then explicitly filters the disabled source."),
            "runs", obj("fastestFirst", failure("fastestFirst"), "weighted", failure("weighted"))));
        System.out.println(json(obj("schemaVersion", 1, "execution", "build-time-java-policy",
            "fixtureVersion", 1, "transferPerformed", false, "scenarios", scenarios)));
    }

    private static String json(Object value) {
        if (value == null) return "null";
        if (value instanceof String) {
            String s = (String) value;
            return "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n").replace("\r", "\\r") + "\"";
        }
        if (value instanceof Boolean || value instanceof Number) return value.toString();
        StringBuilder result = new StringBuilder();
        if (value instanceof Map) {
            result.append('{');
            boolean first = true;
            for (Object entry : ((Map<?, ?>) value).entrySet()) {
                Map.Entry<?, ?> pair = (Map.Entry<?, ?>) entry;
                if (!first) result.append(',');
                first = false;
                result.append(json(pair.getKey())).append(':').append(json(pair.getValue()));
            }
            return result.append('}').toString();
        }
        result.append('[');
        boolean first = true;
        for (Object item : (List<?>) value) {
            if (!first) result.append(',');
            first = false;
            result.append(json(item));
        }
        return result.append(']').toString();
    }
}
