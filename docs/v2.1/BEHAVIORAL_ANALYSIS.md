# Descriptive findings
|Site|Actions direct / inspect / keyboard|Distinct sanitized URLs each|Pairwise action-kind edit distance range|Pairwise URL Jaccard|
|---|---|---|---|---|
|HK Explorer|8 / 8 / 8|1|1–2|1|
|KneeUp|8 / 8 / 8|2|1|1|
|Wan|7 / 8 / 8|4|1–3|1|

Direct and inspect chose different first navigation targets at KneeUp. Keyboard used Skip to content on Wan. Prescribed probes explain part of the variation. All URL sets coincided within each site, including the image on Wan. Timing ranged from 8.171 to 11.938 seconds including startup. No statistical test. RQ2 has descriptive rule evidence only. RQ1, RQ3 and RQ4 remain open.

Actions include initial visits and stop markers. Distance uses unit insertion, deletion and substitution costs. Jaccard uses intersection over union, dropping query and fragment. Depth counts URL transitions. Repetition uses action, target and observed URL. Success denominator is completed scored attempts including failure and timeout. Partial rate requires a defined observed milestone without success. Missing denominators give null. Recovery fraction uses recorded retries or relocations and is a proxy. Raw DOM and screenshots are observations. Comments are self-reports. Warnings are automated checks. Interpretations require validation.
