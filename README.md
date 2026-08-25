# Sequence winners

Count of same-color chip runs of length **at least 5** on the photographed Sequence board.

Directions: left→right, top→bottom, diagonal ↘, diagonal ↙.  
Corner FREE spaces count for both colors. Each maximal run of length ≥ 5 counts as one sequence.

## Result

| Color | Sequences |
|-------|-----------|
| Green | **3** |
| Red   | **9** |
| **Total** | **12** |

### Green (3)
1. Vertical — column 2, rows 5–9  
2. Vertical — column 6, rows 5–9  
3. Diagonal ↙ — (6,8) → (10,4)

### Red (9)
1. Horizontal — row 1, cols 4–10 (includes top-right free)  
2. Horizontal — row 3, cols 6–10  
3. Horizontal — row 4, cols 2–7  
4. Horizontal — row 10, cols 6–10 (includes bottom-right free)  
5. Vertical — column 7, rows 1–5  
6. Vertical — column 10, rows 3–8  
7. Diagonal ↘ — (1,6) → (5,10)  
8. Diagonal ↘ — (3,1) → (7,5)  
9. Diagonal ↙ — (6,10) → (10,6)

## Reproduce

```bash
python3 count_sequences.py
```
