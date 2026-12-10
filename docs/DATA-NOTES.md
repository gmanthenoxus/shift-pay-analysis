# Data notes

Everything that surprised me in the data, and every judgement call. If you get a different answer, the reason is probably in here.

## ONS file quirks

1. **Job codes carry a hidden apostrophe.** ONS stores codes as text like `'9231`. The ingest strips it. Without that, every row gets dropped and you get an empty file.
2. **Table numbers moved in 2026.** Table 14.5a is gross hourly pay and 14.6a is hourly pay excluding overtime (the reverse of what you might expect). The ingest matches tables by their title, not their number.
3. **Headers span three rows.** "Number of jobs (thousand)" is split over three cells. The ingest finds the header row by looking for "Code" and "Median".
4. **Suppressed cells.** ONS hides estimates that are too unreliable (marked `x`, `:` or `..`). They stay blank. Nothing is filled in.
5. **The "All employees" row** has no job code. The ingest keeps it with the code `ALL` and uses it as the UK benchmark.

## Judgement calls

| Call | Why |
| --- | --- |
| Overtime share uses averages, not medians | ONS overtime medians only cover people who did overtime. A median of £88 against an average of £21 is impossible otherwise. Averages cover everyone. Checked: mean gross minus mean pay excluding overtime equals mean overtime pay exactly |
| Extra hour valued at median gross hourly pay | Overtime adds 0 to 24p an hour in these jobs, so a normal-rate hour is the honest model |
| Hours to match the UK typical week = (UK median week minus job median week) / job median hourly rate | An earlier version divided the UK median week by the job's hourly rate. Medians don't combine like that, and it overstated the gap (53 hours instead of 8.3 for guards). Fixed on 8 Dec 2026 |
| Full-time employees only | Part-time hours would make the hours comparison meaningless |
| Five jobs | Security guards (9231) plus four frontline shift jobs with large samples: care workers (6135), healthcare assistants (6131), warehouse operatives (9252), HGV drivers (8211) |

## Checks run

- Mean paid hours total equals basic plus overtime, to within 0.1 hours, for every job.
- Take-home for the guard median (£35,336) worked out by hand: £4,553 tax, £1,821 NI, £28,962 net. Matches the code.
- Universal Credit 55% clawback confirmed on GOV.UK, December 2026.
