## Summary

Describe the change and motivation.

## Checklist (Convex + Sequence)

- [ ] All database writes are in Convex mutations (no writes in queries).
- [ ] Queries use the correct indices (`withIndex`/`withSearchIndex`).
- [ ] Job claiming is atomic (assign + set status `processing`).
- [ ] Protein sequence validation enforced server-side (AA set, length, FASTA cleanup).
- [ ] If adding/changing sequences, include them under `protein-folding-api/sequences/`.

## Sequence Validation Results (optional)

If you added/changed sequences, run:

```
cd protein-folding-api
npm run seq:lint
```

Paste the JSON summary here.

