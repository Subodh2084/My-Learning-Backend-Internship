# Day 29: Retries & Idempotent Work

## 🎯 Concepts Mastered
1. **Idempotency Keys (`Idempotency-Key`):** Guarantee that multiple transmissions of the identical payload result in only one underlying database write or report generation.
2. **Bounded Retry Ceilings:** Limiting retry attempts to a strict maximum (3 attempts) to prevent cascading stampedes and server thread pool exhaustion.
3. **Response Replay:** Seamlessly returning the original response payload when a duplicate key is presented.

---

## 🔁 Flow Diagram

```
[Client] ---> (Request with Idempotency-Key) ---> [IdempotencyManager]
                                                         |
                                        +----------------+----------------+
                                        | (Key Found & Completed)         | (New Key)
                                        v                                 v
                              [Replay Saved Output]            [Execute with Max 3 Retries]
                                                                          |
                                                                          v
                                                                 [Save & Return Output]
```

---

## 🧪 Acceptance Check

Run the idempotency suite:
```powershell
python test_day29.py
```
- [x] Duplicate requests return identical outcome without repeating side-effects.
- [x] Transient failures recover on attempt 3.
- [x] Hard failures abort cleanly after exactly 3 bounded attempts.
