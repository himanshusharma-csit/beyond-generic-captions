# Search strings (one exact query per source)

All searches were run on 16 October 2026 (Table S1 of the supplementary material). Every string below is reproduced exactly as run; hit counts are logged in `data/search_log.csv`.
Common limits for Scopus: publication years **2021–2026**, document types **article + conference paper** (S3: review articles), language **English**.

## Scopus (run by the authors through Bennett University access)

**S1 — main query, search of record (5,998 records)**
```
( TITLE-ABS-KEY ( "image caption*" OR "image description generation" OR "image-to-text generation" OR "caption generation" OR "visual captioning" OR "describing images" OR "radiology report generation" OR "medical report generation" OR "chest x-ray report generation" OR "pathology report generation" OR "change caption*" OR "entity-aware caption*" OR "news image caption*" OR "remote sensing image caption*" ) )
AND PUBYEAR > 2020 AND PUBYEAR < 2027
AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "cp" ) )
AND ( LIMIT-TO ( LANGUAGE , "English" ) )
```

**S2 — gap query (3,087 records).** Domain-native and task terms that S1 cannot match because they do not contain "image caption*" or "caption generation".
```
( TITLE-ABS-KEY ( "dense caption*" OR "paragraph caption*" OR "detailed caption*" OR "region caption*" OR "diagnostic caption*" OR "medical image caption*" OR "fashion caption*" OR "product caption*" OR "product description generation" OR "e-commerce caption*" OR "artwork caption*" OR "art caption*" OR "painting caption*" OR "cultural heritage caption*" OR "underwater caption*" OR "underwater image description" OR "stylized caption*" OR "stylised caption*" OR "sentiment caption*" OR "affective caption*" OR "emotional caption*" OR "personality caption*" OR "news caption*" OR "hashtag generation" OR "alt-text generation" OR "alt text generation" OR "traffic scene caption*" OR "multilingual caption*" OR "cross-lingual caption*" OR "remote sensing caption*" OR "remote sensing image description" )
  OR TITLE-ABS-KEY ( "report generation" AND ( radiolog* OR "x-ray" OR "medical imag*" OR histopatholog* OR "chest radiograph*" ) )
  OR TITLE-ABS-KEY ( caption* AND ( "multimodal large language model*" OR "large vision-language model*" OR "vision-language model*" OR "vision language model*" ) ) )
AND PUBYEAR > 2020 AND PUBYEAR < 2027
AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "cp" ) )
AND ( LIMIT-TO ( LANGUAGE , "English" ) )
```
S2 overlaps S1 by design; overlaps are removed as duplicates (same DOI, same title and year; `data/dedup_counts.json`, Fig. 1).

**S3 — review articles (139 records; used only for the comparison with prior surveys in Table 1, not screened).** The S1 block OR the S2 block, with the document-type limit replaced by review articles:
```
( ( TITLE-ABS-KEY ( "image caption*" OR "image description generation" OR "image-to-text generation" OR "caption generation" OR "visual captioning" OR "describing images" OR "radiology report generation" OR "medical report generation" OR "chest x-ray report generation" OR "pathology report generation" OR "change caption*" OR "entity-aware caption*" OR "news image caption*" OR "remote sensing image caption*" ) )
OR ( TITLE-ABS-KEY ( "dense caption*" OR "paragraph caption*" OR "detailed caption*" OR "region caption*" OR "diagnostic caption*" OR "medical image caption*" OR "fashion caption*" OR "product caption*" OR "product description generation" OR "e-commerce caption*" OR "artwork caption*" OR "art caption*" OR "painting caption*" OR "cultural heritage caption*" OR "underwater caption*" OR "underwater image description" OR "stylized caption*" OR "stylised caption*" OR "sentiment caption*" OR "affective caption*" OR "emotional caption*" OR "personality caption*" OR "news caption*" OR "hashtag generation" OR "alt-text generation" OR "alt text generation" OR "traffic scene caption*" OR "multilingual caption*" OR "cross-lingual caption*" OR "remote sensing caption*" OR "remote sensing image description" )
  OR TITLE-ABS-KEY ( "report generation" AND ( radiolog* OR "x-ray" OR "medical imag*" OR histopatholog* OR "chest radiograph*" ) )
  OR TITLE-ABS-KEY ( caption* AND ( "multimodal large language model*" OR "large vision-language model*" OR "vision-language model*" OR "vision language model*" ) ) ) )
AND PUBYEAR > 2020 AND PUBYEAR < 2027
AND ( LIMIT-TO ( DOCTYPE , "re" ) )
AND ( LIMIT-TO ( LANGUAGE , "English" ) )
```

## arXiv (public API, export.arxiv.org)

**A1 — MLLM-era captioning and caption-evaluation preprints (951 records)** (categories cs.CV, cs.CL, cs.MM, cs.AI, eess.IV; submitted 2021-01-01 to 2026-10-16). arXiv API syntax:
```
(( (ti:"image caption" OR ti:"image captioning" OR abs:"image caption" OR abs:"image captioning" OR abs:"image captions" OR abs:"detailed caption" OR abs:"detailed captions" OR abs:"dense captioning" OR abs:"radiology report generation" OR abs:"medical report generation" OR abs:"change captioning")
   AND (abs:"large language model" OR abs:"large language models" OR abs:"multimodal large language" OR abs:"vision-language model" OR abs:"vision-language models" OR abs:"vision language model" OR abs:MLLM OR abs:MLLMs OR abs:LVLM OR abs:LVLMs) )
 OR (abs:"caption hallucination" OR abs:"captioning evaluation" OR abs:"caption evaluation" OR abs:"detailed image captioning" OR abs:"detailed caption evaluation") )
AND (cat:cs.CV OR cat:cs.CL OR cat:cs.MM OR cat:cs.AI OR cat:eess.IV)
AND submittedDate:[202101010000 TO 202610162359]
```
Rationale: arXiv is searched only for the MLLM era, where peer-reviewed versions lag; arXiv records that match a Scopus record (same DOI or title) are removed as duplicates and the peer-reviewed version is kept. Remaining arXiv-only records are flagged `preprint` in all tables.

## Sources not searched
IEEE Xplore, the ACM Digital Library, ScienceDirect and SpringerLink were not searched separately, as Scopus indexes their venues. Web of Science is not available through Bennett University and was not searched.

## Frameworks added by the authors
Twelve frameworks published 2021–2026 were added by the authors based on prior reviews and their influence (`data/tier2_provenance.csv`). Pre-2021 works, cited for background only, were added by the authors and are excluded from all counts.
