# Academic evidence protocol

1. Establish the **exact paper version**: title, authors, year, revision, URL, page count. For a comparison, do this separately for each paper.
2. Reconstruct: application motivation, prior methods, identified gap, thesis, proposed method, training/data, evidence, limitations, conclusions.
3. For every claim, ask: what evidence does the paper provide? Is it a direct measured result, ablation, qualitative example, self-reported comparison, or unsupported author statement?
4. For every quantitative claim, preserve: number, uncertainty, unit, metric direction, dataset, protocol, sample count, baseline, table/figure/page. Distinguish percentage *points* from relative percent improvement.
5. For every figure: inspect visually, not just its caption. Capture figure number, page, axes, legend, source and whether the figure is explanatory or empirical.
6. For every method: explain input, output, assumptions, data flow, runtime sequence, failure case and dependency on previous modules. Distinguish model training from online inference and controller frequency from language-model frequency.
7. For comparison: build old/new module mapping; mark `added`, `retained`, `modified`, `removed`, or `unknown`. No statement of removal based solely on absence of mention. Speedups require matched baselines.
8. Maintain an audit list of uncertain statements and inaccessible evidence. Keep unknown rather than fill gaps with guesses.
9. Avoid overclaiming: one real-world demonstration does not prove all environments safe; simulation statistics do not prove physical robustness; a whole-module ablation does not isolate all submodules.
10. Keep the author's thesis separate from the reader's critical assessment.
