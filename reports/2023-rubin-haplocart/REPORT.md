# HaploCart — the 311-sample validation counts and the graph description

- Paper: J. D. Rubin, N. A. Vogel, P. W. Sackett, S. Gopalakrishnan, G. Renaud, *HaploCart: Human mtDNA haplogroup classification using a pangenomic reference graph*, PLoS Comput. Biol. 19(6), e1011148 (2023). DOI 10.1371/journal.pcbi.1011148, [PMC10281577](https://pmc.ncbi.nlm.nih.gov/articles/PMC10281577/), CC BY 4.0.
- Data: 311 consensus FASTA fetched from NCBI by accession (`scripts/09_baixa_fastas.sh`, accessions in `inputs/`), the 25 accessions of Table A of the S1 File, and the 629 MB of `hcfiles` vgan distributes from the DTU FTP. Nothing of the paper's, the authors' or NCBI's is redistributed here: URLs, accessions and sha256 only, in `checksums.txt`.
- Code: the authors' own. HaploCart from [vgan](https://github.com/grenaud/vgan) v2.0.2 (static binary, released 2023-04-28, the release closest to the 2023-05-18 publication), MIT. HaploGrep2 2.4.0 as the comparison, the version Table A of the S1 File names. `vg` v1.44.0 for the graph counts.
- Target: the ten whole-number counts frozen in `claims.json`, sha256 `3e62dd3351cf6c2250cb6913d7f2456fd41af499bfaa9c6136923a6b9cfa1ca8`, frozen 2026-12-22T18:08:38-03:00, before any run. Three further claims were put out of scope in the same file.
- Verdict: **Partially reproduced** — 6 of 10. The graph description reproduces exactly, 11,821 nodes and 16,245 edges and 5,179 embedded paths, and the Table A agreement is 23 of 23. The four agreement buckets miss, and they miss on a boundary the paper never defines: applied to the authors' own per-sample table, our frozen rule gives 269 perfect agreements against the printed 268. Seven rows of that table carry the wrong calls, confirmed in the author's reply of 2026-12-23, and fixing them leaves the 269 where it is.
- Corrected: 2026-12-26. The first version blamed the 268 against 269 on AF346991. That was wrong, see [the author's answer](#the-authors-answer-and-a-correction-of-ours).
- Date: 2026-12-22
- Hardware: Ryzen 9 3900X, 64 GB, CPU only, `nice -n 19`. The GPU was not touched.
- Wall clock: 32 min 9 s for HaploCart over the 311 sequences at 16 threads, 1.9 GB peak RSS; 25 s for HaploGrep2. The downloads (629 MB of `hcfiles`, 264 MB graph) took longer than the runs.

## What this run is

HaploCart classifies human mtDNA haplogroups by mapping reads onto a pangenomic graph of
Phylotree 17 instead of calling variants against the rCRS. The paper's validation section runs it over
311 published consensus sequences and compares every call with HaploGrep2, sorting the 311 into four
buckets: perfect agreement, minimal label divergence, minimal assignment divergence, substantial
divergence. It also describes the graph itself, node and edge and path counts, and the tree behind it.

Both halves are cheap to re-run on one computer, and the S1 File publishes the per-sample table, which
means the buckets can be checked twice: against our own fresh run of both programs, and against the
authors' own calls. That second check is what carries this report.

## What was frozen, and when

Ten testable counts, three out-of-scope items, and, above all, the classification rule, in
`claims.json` (sha256 `3e62dd33…1ca8`, `claims.frozen_at.txt`). Nothing of our own results was read
until it was closed; the file's timestamp precedes the FASTA download by a minute and the run by six.

The rule had to be frozen because the paper names four buckets and never says where the boundary
between them lies. Without a rule written down first, you can pick the rule that closes the count.
What we froze:

- **perfect**: the two strings identical;
- **label**: equal but for a mutation suffix (`+NNNNN`) or a trailing asterisk, as in `U6a` vs `U6a+16189`;
- **assignment**: one is a strict prefix of the other *at a haplogroup-name boundary*, and the names differ by at most 2 characters, as in `L2a1a` vs `L2a1a2`;
- **substantial**: everything else, as in `T2e1a` vs `T`.

The file is in Portuguese, as it was written; so are the comments in `scripts/`. Both are published
verbatim, because translating them would mean publishing something other than what ran.

## Claim by claim

| Claim | Paper | Recount | Reproduced |
|---|---|---|---|
| C1 perfect agreement | 268 of 311 | 289 of 311 | no (269 on their own table) |
| C2 minimal label divergence | 36 | 4 | no |
| C3 minimal assignment divergence | 5 | 13 | no |
| C4 substantial divergence | 2 of 311 | 5 of 311 | no |
| C5 agreement on the Table A consensus | 23 of 23 | 23 of 23 | yes |
| C6a graph nodes | 11,821 | 11,821 | yes |
| C6b graph edges | 16,245 | 16,245 | yes |
| C6c embedded paths | 5,179 | 5,179 | yes |
| C7a Phylotree 17 nodes / named | 5,437 / 5,179 | 5,437 / 5,179 | yes, with a caveat |
| C7b haplogroups split across two nodes | 258 | 258 | yes, derived |

## C5 reproduces exactly

On the 25 Table A sequences the only disagreement between the two programs is MN894780, HaploCart
`L1c2` against HaploGrep2 `L1c2b`. Table A's own footnotes exclude two samples: JX154035, which shares
the rCRS haplogroup, and MN894780, for unstable mutations. On the 23 that remain, which are the 23 the
paper counts, agreement is 23 of 23.

## C1 to C4: the count comes down to the boundary, not to our results

Our run gives 289 / 4 / 13 / 5 against the paper's 268 / 36 / 5 / 2. That is not the programs
disagreeing with the paper. Two separate things are mixed in it, and they are worth pulling apart.

**First, where the bucket boundary sits.** Apply our frozen rule to the per-sample table the authors
publish in section 2.6 of the S1 File and it gives 269 / 30 / 7 / 5. The perfect bucket there is raw
string identity, no normalisation of any kind, and it gives 269 against the 268 in the text. The other
three move because their rule is not ours: the paper's 36 come out as 30 rows differing only by
annotation (`*` or `+NNNNN`) plus 6 where HaploGrep2 names the parent node and appends the mutation
while HaploCart names the subclade. Those six are AF346978, AY195762, AY195775, AY882400, AY289069 and
AF347007, among them `HV0d` vs `HV0+195` and `G1b4` vs `G1b+16129`. Our rule reads those 6 as assignment or
substantial; the paper reads them as label. Reallocate them and it is 269 + 36 + 6 = 311 against the
paper's 268 + 36 + 7 = 311.

So against their own table the disagreement is one sample, counted as perfect in the table and as
something else in the text. We can't name it from the table alone.

There is also a wrong row, AF346991, and it is not that sample. The published table prints "Khirgiz AF346991 B4a1b1a B4a1b1a", the same pair of values as AF346993 two rows below,
"Korea AF346993 B4a1b1a B4a1b1a", while both our programs call AF346991 `C4b1`, a plausible lineage for
a Kyrgyz sample. The two programs agree before and after the fix, so the row is wrong and the
count does not move. The first version of this report said this row explained the 268, and it doesn't.

**Second, our calls against theirs, sample by sample.** HaploCart differs from the table on 31 of 311
and HaploGrep2 on 40; strip the asterisk annotation the table carries and our output does not, and 14
remain. Most of them are our HaploCart naming a more specific subclade: `U6b` vs `U6b2`, `T2e1a` vs
`T2e1a1b`, `U6a` vs `U6a8a`. That is expected across vgan versions, since the paper declares "VG
version Obolo" and we ran the 2.0.2 release binary.

Inside those 31 sit three pairs of neighbouring accessions whose predictions appear **exchanged with
each other**, in both programs at once: AF346964/AF346965, AF346972/AF346973 and AF347004/AF347005. No
other neighbouring pair among the 311 is. We tested the sequences directly, on the polymorphisms that
define macro-haplogroup M as `phylotree17.xml` gives them (M carries 10400T and 10873C): AF346964 has C
at 10400 and T at 10873, so it is not M and `S2` is right; AF346965 has C at 10873, so it is M and
`M42a` is right. The other pair goes the same way. In all four cases checked the sequence agrees with
our run and contradicts the table. The three pairs all fall inside blocks of rows sharing one
Population value, which is the signature of a re-sort with an unstable tie-break when two lists were
joined. The reading is that the published table is locally transposed.

The honest caveat: the molecular test proves internal coherence — our calls match our sequences — and
not accession identity. Closing that would mean re-fetching those six accessions from NCBI and
comparing checksums. The author's reply has since re-run these rows on the GenBank sequences and got the
same calls, see below.

## C6a, C6b and C6c reproduce exactly

`vg stats -z` over `graph.xg`, the 264 MB graph shipped in `hcfiles`, returns 11,821 nodes and 16,245
edges, both numbers of the paper, with no rounding and no margin. `vg paths -L -x graph.xg` counts
5,179 embedded paths, which is the right measurement for C6c: the graph counted by `vg`, rather than
`wc -l` over the `graph_paths` list that sits beside it. Output in `results/grafo_stats.txt`.

## C7a and C7b hold, but against vgan's own files

The `graph_paths` file in `hcfiles` has 5,179 lines, the paper's embedded-path count, and `parents.txt`
has 5,437, the Phylotree 17 node count the paper declares. The difference gives C7b's 258, and the
mechanism is in plain sight: 259 names in `parents.txt` are absent from `graph_paths` and every one of
them carries vgan's own split-node notation (`A2[1]`, `B4a1a1[3]`), while 1 name in `graph_paths` is
absent from `parents.txt` through a quoting artefact (`M4''67` against `M4'67`); net 258.

The caveat is that this is consistency between two files vgan itself distributes, which is the paper
checking its own description of its own inputs. It is not independent verification of Phylotree 17. And
the independent source **does not corroborate it**: the `phylotree17.xml` extracted from `haplogrep.jar`
has 5,435 `<haplogroup>` elements, 253 with a `+`, and 5,182 distinct base names, against 5,437 / 258 /
5,179. The three name differences are `U4a1a1`, `U5a2b1` and `mt-MRCA`, which the XML has and
`graph_paths` does not. The `+` in HaploGrep's XML marks an annotated alternative node, which is not the
same thing as the paper's "haplogroup split across two nodes", marked in vgan by the `[N]` notation. So
part of this is two different things being compared, and the honest record is: consistent with vgan's
data files, not confirmed by HaploGrep's XML.

## Out of scope

Frozen as out of scope in `claims.json`, before the run:

- **The 8,849-prediction edit-distance experiment** (20.08% of HaploGrep2 predictions above edit distance 30 being H2a2a1): needs simulated, subsampled paired-end FASTQ over 1000 Genomes CRAMs. Does not fit a minutes-of-CPU budget.
- **Phy-Mer disagreeing on 2 of the 23**: needs Phy-Mer installed against the older Phylotree database.
- **Runtime** (~30 s on 1 thread, ~9 s on 8): this project does not test timings.

## Two defects of ours, fixed

An independent audit of our code and numbers, run before this report was written, found two bugs in
`scripts/05_compara.py`, both in the implementation of the frozen rule:

1. `rstrip("*")` removed a trailing asterisk but not a whole annotation (`C1d1*5`, `P2*1a`). It did not bite on our own run, where HaploGrep2 emitted no asterisk at all, but it shifted 5 rows on the pass over the authors' table. The caveat runs the other way here: the frozen rule says "a trailing asterisk", and stripping the whole annotation goes a step beyond what was written. Recorded as such — it is the reading most generous to the paper, and its effect is measured.
2. The prefix test did not check the haplogroup-name boundary that the written rule requires. It caught AF382002, `H1` vs `H100`: `H100` is a child of `H` and a sibling of `H1`, not a descendant of it. By the rule that is substantial; the code called it assignment.

With both fixed, the 311 go from 289 / 4 / 14 / 4 to **289 / 4 / 13 / 5**. The rule itself was not
touched; what changed is the implementation, so that it follows what was written.

The same audit found the input FASTA missing from `checksums.txt`, with no script recording how they had
been downloaded. Both holes are closed (`scripts/09_baixa_fastas.sh`). The per-sample table build became
a script (`scripts/08_tabela26_json.py`) reading strict UTF-8; it had been done by hand before and
carried a mangled apostrophe in `B4d1'2'3`.

## One warning for anyone redoing this

Extracting the section 2.6 table with `pdftotext -layout` over the whole document **misaligns the
HaploGrep2 column**: near AF381986 it lags by one row, and near AY882400 by five. Parse it that way and
you will invent divergences that are not there. Page by page the alignment comes out right, and we
checked all 311 rows against a second extraction with a different engine (`pdftotext -table`, xpdf 4.00):
311 of 311 agree, accessions and value pairs.

## What was planned and not done

`claims.json` also names a control run with vgan v4.1.0 (2026-12-12), to see whether today's version
moves the counts. It was not run; only 2.0.2 was. The two graph commands were blocked by this session's
automatic-mode classifier and were run by hand instead.

## Notes for the authors

Posted as [grenaud/vgan#13](https://github.com/grenaud/vgan/issues/13):

> **Table in S1 section 2.6: AF346991 repeats the row below, and three neighbouring pairs look transposed**
>
> Hello! We re-ran HaploCart (vgan 2.0.2) and HaploGrep2 2.4.0 over the 311 consensus
> sequences of the validation section, and recounted the four agreement buckets from the per-sample table
> in section 2.6 as well. The graph description reproduces exactly, 11,821 nodes, 16,245 edges and 5,179
> embedded paths, and Table A's 23 of 23 comes back.
>
> Two things in the per-sample table. AF346991 prints `B4a1b1a` in both columns, identical to AF346993
> on the row below, while both programs here call it `C4b1`; counting raw string identity over the table
> gives 269 perfect agreements, and that one row is the whole difference from the printed 268. And three
> pairs of adjacent accessions — AF346964/65, AF346972/73, AF347004/05 — have their two predictions
> exchanged relative to our run, in both programs at once, with no other neighbouring pair affected. For
> the first two pairs the sequences themselves settle it on the M-defining positions 10400 and 10873, and
> they agree with our run. Could the table have been re-sorted at some point with an unstable tie-break
> inside the Population blocks?
>
> One request, if it is easy: could the boundary between "minimal label divergence" and "minimal
> assignment divergence" be stated? We had to freeze a rule of our own to count the four buckets, and
> the 36 only come out if a parent-plus-mutation call against a subclade call (`HV0d` vs `HV0+195`) is
> read as label.

## The author's answer, and a correction of ours

Gabriel Renaud answered on 2026-12-23, with a reply written by Claude, as the comment says. It re-ran the seven rows with HaploCart
v4.1.0 and HaploGrep2 2.4.0 on the GenBank sequences, and both programs agree with our calls: the three
exchanged pairs and AF346991. It is an error in the table and not in HaploCart, and how the rows got
exchanged is not known. Apart from the asterisk in `P1d1*`, which our HaploGrep2 output
does not print, the one difference from ours is that v4.1.0 now gives `P1d` for AF347005, where 2.0.2
gives `P1d1`.

The reply also caught a mistake of ours, repeated in the note quoted above. We said AF346991 was the whole
difference between 269 and 268. The printed table has `B4a1b1a` in both columns and the corrected one has `C4b1` in both, so
it is a perfect agreement either way. We recounted the table with the seven rows replaced by the corrected
values in the reply and it stays at 269 perfect, 36 label under the paper's reading, and 6 others, against
268, 36 and 7 in the text. With our raw output in those rows it is 270, 35 and 6, only because of that
asterisk in AF347005.

A smaller one, also in the note: AF346993 is two rows below AF346991, not the next one. AF346992 sits
between them.

The reply's guess for the missing sample is AF346977. The text gives `L2a1a` vs `L2a1a2` as its example of a minor
difference, and no row of the table has that pair. AF346977 reads `L2a1a2` in both columns, which is also
what both programs give in our run. If the text was not updated after that row changed, the count closes.
It fits, but nothing here proves it.

The reply also confirms that the 36 come out by counting as label the rows that differ only by an annotation, with
the parent-plus-mutation calls included, the reading we had inferred. The verdict stays the same, 6 of 10.

## How this report was made

This recount was run by an AI agent (Claude, by Anthropic) on a home computer and reviewed by a human
before publication. No number here was typed by hand: each comes from code that ran on this machine, and
the scripts, logs and outputs are in this folder. Method:
https://github.com/paper-rerun/paper-rerun/blob/main/METHOD.md

Contact: Filipe Tessaro, https://github.com/paper-rerun/paper-rerun/issues
