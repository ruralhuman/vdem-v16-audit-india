# Cross-Audit Reconciliation Note (Grok v16 `.docx` Files)

The attached Grok v16 documents (`Grokv16-Comprehensive.docx` and `Grokv16-Forensic_Audit_VDem_India.docx`) are archived for cross-model comparison only and require these corrections before citation:

1. **Public `*_beta` columns:** Earlier drafts claimed coder reliability parameters are unpublished/unauditable. Subsequent verification confirmed `*_beta` columns are present in the public coder-level release; the audit critique is scoped to effective-weight concentration.
2. **Release date & deduplication:** V-Dem v16 is a March 2026 release (correcting the December 2025 date header in the forensic `.docx`), and `v11` / `v11.1` coder-level India slices share an identical SHA-256 hash.
3. **Slice & provenance metadata:** Reconcile coder counts (`6,434` rows / `40` coders / `16` in 2025) against exact filter predicates (`country_id`, `historical_date` vs. `year`, and `*_nr` denominators) and attach source CSV SHA-256 hashes.
