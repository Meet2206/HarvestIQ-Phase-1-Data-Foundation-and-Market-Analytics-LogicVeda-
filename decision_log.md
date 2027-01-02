# Decision Log

### Decision: Provisional Collection-Point Identifier

**Decision:** VILLAGE will be treated as the provisional collection-point identifier for the first version of HarvestIQ.

**Status:** Accepted provisionally by Shalini.

**Validation deadline:** 5 January 2027.

**Validation requirement:** Validate VILLAGE against the transaction data and confirm whether it reliably identifies collection points.

**If validation fails:** Identify and validate an alternative collection-point mapping.

**Delivery commitment:** 15 January 2027, conditional on successful mapping validation. If VILLAGE fails validation, the revised delivery date is 22 January 2027.

**Client approval:** Shalini accepted the revised scope and delivery commitments.

### Decision: Validation of VILLAGE as Collection-Point Identifier

**Validation date:** 2 January 2027  
**Status:** Failed

**Provisional assumption:** `VILLAGE` was proposed as the collection-point
identifier for the Mulbagal margin analysis.

**Validation performed:** Purchase records (`BUY`, `PUR`, `PURCHASE`) were
grouped by the three observed Kolar collection points in `MARKET` and their
corresponding `VILLAGE` values.

**Evidence:**

- Kolar yard: 1,287 purchase records and 10 distinct village values.
- Mulbagal point: 1,220 purchase records and 10 distinct village values.
- Srinivaspur point: 1,307 purchase records and 10 distinct village values.
- All ten village values appear across all three collection points.

**Finding:** `VILLAGE` does not uniquely identify a collection point. It cannot
safely be used as the collection-point key.

**Decision:** Do not use `VILLAGE` as the collection-point identifier. Retain it
as a separate village attribute. `MARKET` is the observed candidate
collection-point field for purchase records, subject to client confirmation.

**Next action:** Confirm the meaning and suitability of `MARKET` with the
client and document the approved alternative mapping before completing
collection-point margin calculations.

**Impact:** Collection-point margin analysis remains dependent on confirmation
of the alternative mapping. The revised delivery date of 22 January 2027
applies because the provisional `VILLAGE` mapping failed.

### Additional Evidence: Alternative Collection-Point Mapping

**Validation date:** 2 January 2027  
**Purchase records examined:** 5,089

| `MARKET` value | Records |
|---|---:|
| Srinivaspur point | 1,307 |
| Kolar yard | 1,287 |
| Mulbagal point | 1,220 |
| Missing | 1,275 |

**Additional finding:** All 5,089 purchase records have a nonblank `VILLAGE`
value. However, the ten distinct village values occur across all three
recognized collection points. Therefore, village presence does not establish
collection-point identity.

**Decision:** `MARKET` is the stronger candidate for identifying collection
points in purchase records, but its 25.05% missing-value rate prevents
complete collection-point attribution.

**Pending action:** Investigate the 1,275 purchase records with missing
`MARKET` values for a documented alternative source of collection-point
identity. Do not infer collection points from `VILLAGE` alone. Obtain client
confirmation before assigning missing records.

### Additional Evidence: PARTY_CODE Mapping Validation

**Validation date:** 2 January 2027

**Records examined:** 1,275 purchase records with missing `MARKET`.

The `PARTY_CODE` field was compared against historical purchase records with
one of the three recognized `MARKET` values.

| Mapping status | Missing-MARKET records | Distinct party codes |
|---|---:|---:|
| Multiple known collection points | 1,218 | 395 |
| Unique known collection point | 4 | 1 |
| Missing `PARTY_CODE` | 53 | 0 |

The four potentially mappable records all belong to `F1351` and have
`Mulbagal point` as the sole historically observed market. They remain review
candidates, not approved assignments.

**Finding:** `PARTY_CODE` does not provide a reliable general-purpose
collection-point mapping. Most missing-market records belong to parties
previously associated with multiple collection points.

**Decision:** Do not automatically infer collection points from `PARTY_CODE`.
The four records associated with one historically observed collection point
remain candidates for further review, not approved assignments.

**Current position:** All 1,275 purchase records remain without a verified
collection-point assignment in the clean data. `VILLAGE`, `PARTY_CODE` and
`TRUCK_NO` cannot currently establish a reliable complete alternative mapping.

**Next action:** Review the four potentially mappable records and seek client
clarification for the remaining missing collection-point information. Preserve
original `MARKET` values without overwriting or imputing them.
