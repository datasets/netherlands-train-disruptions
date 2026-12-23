Broken-down trains caused 2,400 of the 6,700 disruptions announced on the Dutch railway in 2025, more than one in three. This dataset lists 62,500 disruptions announced from 2011 to 2025, with their line, cause, start, end and length, and their stations since 2017.

## What stands out

- **Broken-down trains have been the most common cause every year since 2014.** In 2025 they caused nearly five times as many disruptions as signal failures, the next cause. Half were over within 28 minutes, against two hours for signal failures.
- **A typical disruption in 2025 lasted 51 minutes.** That is the middle value. More than a quarter went on for two hours or longer.
- **The two busiest days were both storms in 2023.** [Storm Ciarán](https://en.wikipedia.org/wiki/Storm_Ciar%C3%A1n) on 2 November saw 59 disruptions and [Storm Poly](https://en.wikipedia.org/wiki/Storm_Poly) on 5 July saw 54. An ordinary day in 2025 had 18.
- **Slippery track is an autumn problem, but a small one.** Three in four cases since 2011 fell between October and December, yet there were only 170 in 15 years.

## Data

- `data/disruptions.csv`: one row per disruption.
- `data/disruptions-by-year.csv`: how many each year, how many lasted under an hour or longer, and the middle length.
- `data/cause-groups-by-year.csv` and `data/causes-by-year.csv`: the same by the publisher's nine groups of causes, and by single cause.
- `data/lines-by-year.csv`: the same by railway line. One disruption can count on several lines.

We calculated the yearly tables. Two disruptions had no cause group, so we used the publisher's group for the same cause.

## Caveats

- **Do not read the rise from 1,800 in 2011 to 6,700 in 2025 as a railway getting worse.** Rijden de Treinen says that from 2017 a new system at NS, the main train company, announced disruptions sooner and so caught more short ones. It says earlier and later years cannot be compared.
- A disruption is a message from NS, sent as a rule when several trains are delayed or cancelled. One incident can lead to several messages.
- **The end of 2023 is missing.** The publisher's file stops on 21 December 2023, and 153 later disruptions on its website are not in it. The year should be about 5,320, not 5,170.
- **Lengths before 2017 are measured differently.** They are often 14 to 27 minutes shorter than the time from start to end, and the publisher does not say why. Counted from start to end, 2016 had 860 disruptions under an hour, not 1,200. From 2017 the two agree.
- Some disruptions stayed open for weeks, so use the middle length, not the average.
- Ten disruptions from 29 and 30 September 2024 appear twice in the source, under different ids.
- Planned engineering work is mostly absent: that group is mainly repairs and unexpected or overrunning work.
- Cause names changed over the years, notably for accidents in 2020, so compare groups rather than single causes over time. "Damaged railway bridge" appears in two groups: accidents and infrastructure.
- Stations are given from 2017. About 1,200 rows, nearly all from 2012 to 2016, have no line.

## Source and licence

Rijden de Treinen, [Open data about train disruptions](https://www.rijdendetreinen.nl/en/open-data/disruptions), collected from NS announcements. Licensed under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/deed.en): use it for any purpose, and credit Rijden de Treinen. Retrieved 23 December 2026.

## Upkeep

Updated annually. Rijden de Treinen adds each finished year early in the next (2026 is due by March 2027). A monthly job checks for it, rebuilds the files with `python3 scripts/build.py` and tests them.
