#SECOND-KNOWLEDGE-BRAIN.md - Remote Workspace Ergonomics & Circadian Lighting Designer

> Self-improving domain knowledge base for `remote-workspace-ergonomics-designer` (idea #190).
> Grown by `tools/knowledge_updater.py` (recommended weekly cron). Every entry carries a
> relevance score (0-1) and a source hash for de-duplication. Entries below are the curated
> v1 seed (foundational references for each framework); the crawler appends newer findings
> above the `## Knowledge Update Log` section.

## Core Concepts & Frameworks
### ISO 9241 (Ergonomics of human-system interaction)
International standard family for display, input-device and workstation layout requirements.
Key parts used by this skill: ISO 9241-5 (workstation layout / display), ISO 9241-410 (input
devices, physical), ISO 9241-303 (display requirements), ISO 9241-307 (display glare/reflection).

### ANSI/HFES 100 & OSHA Computer Workstation eTool
US human-factors standard and the OSHA checklist for neutral posture, monitor height, chair and
keyboard placement. The OSHA eTool provides the actionable, free-to-replicate neutral-posture
checklist used as the D1/D2 baseline.

### RULA / REBA postural assessment
RULA (Rapid Upper Limb Assessment, McAtamney & Corlett 1993) and REBA (Rapid Entire Body
Assessment, Hignett & McAtamney 2000) produce validated grand scores (RULA 1-7, REBA 1-15)
mapped to action bands. Used for D2 (RULA) and D6 (combined RULA/REBA risk).

### WELL Building Standard v2 (Light concept)
Evidence-based standard for equivalent melanopic lux (EML), glare and circadian lighting design.
Features L01-L05 define daylight access, daylight views, circadian lighting (m-EDI targets), glare,
and enhanced daylight. Used for D3/D4.

### CIE / WELL Circadian Lighting (melanopic EDI)
CIE System for Metrology of Optical Radiation for ipRGC-Influenced Responses to Light (CIE S 026)
defines melanopic Equivalent Daylight Illuminance (m-EDI). Daytime target >= 250 lux m-EDI at the
eye (WELL v2 L03); evening target <= 10 lux m-EDI (CIE S 026 / WELL v2). Used for D3/D4.

## Key Research Papers (curated seed)
| Title | Authors | Year | Venue | Link | Relevance |
|-------|---------|------|-------|------|-----------|
| RULA: a survey method for the investigation of work-related upper limb disorders | McAtamney & Corlett | 1993 | Applied Ergonomics 24(2) | https://doi.org/10.1016/0003-6870(93)90080-S | 0.95 |
| Rapid Entire Body Assessment (REBA) | Hignett & McAtamney | 2000 | Applied Ergonomics 31(2) | https://doi.org/10.1016/S0003-6870(99)00039-3 | 0.94 |
| ISO 9241-5:1998 - Workstation layout and postural requirements | ISO | 1998/rev | ISO | https://www.iso.org/standard/25575.html | 0.90 |
| OSHA Computer Workstations eTool | OSHA | ongoing | OSHA | https://www.osha.gov/etools/computer-workstations | 0.93 |
| CIE S 026/E:2018 - System for metrology of optical radiation for ipRGC-influenced responses | CIE | 2018 | CIE | https://cie.co.at/publications/cie-system-metrology-optical-radiation-iprgc-influenced-responses-light-0 | 0.96 |
| WELL Building Standard v2 - Light concept (L01-L05) | IWBI | 2020+ | WELL | https://standard.wellcertified.com/light | 0.93 |
| Effectiveness of sit-stand workstations - systematic review | Cochrane Work / Agarwal et al. | 2018+ | Cochrane DB Syst Rev | https://doi.org/10.1002/14651858.CD011518.pub2 | 0.88 |
| Light, sleep and circadian rhythm - review | Wright et al. | 2015+ | relevant journals | https://doi.org/10.1016/j.brdev.2015.09.001 | 0.80 |
| Ergonomic interventions for preventing musculoskeletal disorders in VDU workers - Cochrane | Hoevc et al. | ongoing | Cochrane Work | https://work.cochrane.org/ | 0.82 |
| ANSI/HFES 100-2007 - Human Factors Engineering of Computer Workstations | HFES | 2007 | ANSI/HFES | https://humanfactors.org/publications | 0.90 |

## State-of-the-Art Methods & Tools
- Apply the frameworks above as the scoring backbone (RULA/REBA grand scores + ISO 9241/OSHA
  checklist + WELL/CIE m-EDI targets).
- Prefer the highest available evidence tier (systematic review > meta-analysis > RCT/standard >
  expert opinion > blog).
- Refresh trend-sensitive figures (fixture outputs, prices, m-EDI thresholds, benchmark updates)
  at analysis time via WebSearch; date-stamp any live refresh.
- Use melanopic EDI (CIE S 026) over older EML where both are available; cite the version used.
- Convert RULA/REBA grand scores to a 0-100 health score via the action-band table in
  `sub-ergonomics-scoring` so dimensions are comparable.

## Authoritative Data Sources
| Source | Why it matters |
|--------|----------------|
| [PubMed (occupational ergonomics)](https://pubmed.ncbi.nlm.nih.gov/) | Peer-reviewed musculoskeletal and ergonomics RCTs and reviews. |
| [OSHA Computer Workstations eTool](https://www.osha.gov/etools/computer-workstations) | Authoritative workstation checklist. |
| [WELL Building Standard](https://standard.wellcertified.com/) | Light & ergonomics concept requirements and EML targets. |
| [CIE (International Commission on Illumination)](https://cie.co.at/) | Photometric standards incl. melanopic EDI. |
| [Cochrane Work reviews](https://work.cochrane.org/) | Systematic reviews of workplace interventions. |
| [ArXiv (q-bio.NC, physics.med-ph, cs.HC)](https://arxiv.org/) | Preprints on circadian neuroscience, medical physics, HCI. |

## Analytical Frameworks (used for scoring)
- **ISO 9241** (parts 5, 410, 303, 307) - workstation display/input layout.
- **ANSI/HFES 100 & OSHA Computer Workstation eTool** - neutral posture checklist.
- **RULA / REBA** - validated postural risk scores.
- **WELL Building Standard v2 (Light concept L01-L05)** - EML, glare, circadian lighting.
- **CIE S 026** - melanopic EDI and circadian stimulus.

Scoring dimensions derived from these frameworks: Seating & posture (D1), Monitor & input layout
(D2), Daytime circadian light (D3), Evening light hygiene (D4), Movement & micro-break design (D5),
Overall musculoskeletal risk (D6).

## Self-Update Protocol
- **Crawl sources:** ArXiv (q-bio.NC, physics.med-ph, cs.HC) + the authoritative domain sources above.
- **Search queries:**
  - `RULA REBA validity remote work musculoskeletal 2026`
  - `melanopic EDI circadian lighting office RCT`
  - `sit-stand desk health outcomes systematic review`
  - `home office ergonomics intervention effectiveness`
- **Frequency:** weekly (cron). See README for a crontab example.
- **Append format:** `### [YYYY-MM-DD] <title>` with Authors, Venue, Published, Key finding,
  Relevance score (0-1), Source-hash (dedupe).
- **Dedupe:** skip entries whose DOI/URL hash already exists (`<!--hash:xxxxxxxxxxxxxxxx-->`).
- **Relevance cutoff:** entries scoring < 0.05 are skipped.

## Knowledge Update Log
- **2026-06-18** - Knowledge brain v1 seeded with core frameworks, sources and crawl config for
  idea #190.
- **2026-07-02** - Knowledge brain v1.1: curated foundational references added (RULA, REBA, ISO
  9241, OSHA, ANSI/HFES 100, CIE S 026, WELL v2, Cochrane Work) with DOI/source links and
  relevance scores. Awaiting next scheduled automated crawl.
