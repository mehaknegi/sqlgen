# P09 - Intelligent SQL Query Generator

Converts natural-language questions into SQL, runs **safe read-only** queries on a sample database and explains the results.

- **Live demo:** https://sqlgen-five.vercel.app
- **Team:** Mehak Negi (CO23345)
- **Course:** Neural Networks and Deep Learning Lab - Mini AI Product Project (P09, Category A: Fine-tuned LLM Applications)

## Architecture

```
 Browser (HTML/CSS/JS)
        |  POST /api/query  {question}
        v
 Flask backend (app.py)
   1. generator.py   question -> SQL          (deployed: rule-based baseline | notebook: LoRA fine-tuned flan-t5)
   2. validator.py   text check: single SELECT, no comments, forbidden keywords, LIMIT 100
   3. executor.py    read-only SQLite (mode=ro) + SQLite authorizer (only SELECT/READ allowed)
   4. explain.py     result -> plain-English explanation
        |  JSON {sql, columns, rows, explanation | error}
        v
 Browser renders SQL, table, explanation or a "Blocked" message
```

## AI / ML component
- **Model:** `google/flan-t5-small` (77M params, Apache-2.0), an instruction-tuned encoder-decoder (seq2seq) Transformer.
- **Method:** LoRA (PEFT) - base weights frozen, small low-rank adapters trained on question -> SQL pairs. Loss: token-level cross-entropy.
- **Why fine-tune:** a small pretrained model alone cannot produce SQL for our schema (see baseline result); a few hundred pairs adapt it cheaply.
- **Notebook:** `P09_SQL_LoRA_FineTuning.ipynb` (run on Colab GPU) - trains, evaluates and demos the full pipeline.

## Dataset
- Synthetic, template-generated question -> SQL pairs for the sample DB (3 tables: departments, employees, projects). No private or sensitive data.
- 13 query intents x 4 phrasings. **Phrasings 1-3 -> train (111 examples); phrasing 4 -> held-out test (37 examples).** Test questions use wording never seen in training.
- Saved in `dataset.json` (produced by the notebook).

## Evaluation (same 37 held-out questions)
| Model | Exact match | Execution accuracy | Valid SQL |
|---|---|---|---|
| Base flan-t5-small (no fine-tuning) | 0.0% (0/37) | 0.0% (0/37) | 0.0% (0/37) |
| LoRA fine-tuned | 81.1% (30/37) | 81.1% (30/37) | 89.2% (33/37) |

Source: `results.json`, produced by the notebook (LoRA r=16 on q,k,v,o; 111 train / 37 held-out examples; 25 epochs).
Execution accuracy = the generated query returns the same rows as the gold query; this is fairer than exact match because different SQL can be equivalent.

## Safety (defence in depth)
1. **Validator:** only one SELECT/WITH statement, no `;` / comments, forbidden keywords blocked, results capped at 100 rows.
2. **Read-only connection:** SQLite opened with `mode=ro`.
3. **Authorizer:** SQLite denies every operation except SELECT/READ.
The model output is treated as untrusted input.

## Run locally
```
pip install -r requirements.txt
python app.py              # http://127.0.0.1:5000
pip install pytest && pytest
```
Deploy: push to GitHub, import the repo in Vercel (framework "Other"). No API keys are used, so no secrets are stored.

## Deployment note
Vercel serverless cannot run PyTorch (size limit, no GPU), so the **deployed app uses the rule-based generator** behind the same `generate_sql()` interface. The fine-tuned LoRA adapter is trained, evaluated and demonstrated end-to-end in the notebook; it plugs into `generate_sql()` when hosted on a GPU/inference service.

## Limitations
- Fixed sample schema; template-generated data means scores are optimistic vs real user questions.
- No complex joins, nested queries or multi-turn context; the model may hallucinate columns for unseen phrasing.
- Rule-based deployed generator only understands the supported question patterns.
- Database resets on serverless cold start (data is read-only demo data).

## Contributions and disclosure
- <Name 1>: <e.g. generator, notebook, evaluation>
- <Name 2>: <e.g. validator/executor, UI, deployment>
- AI coding assistant (Claude) was used to help draft code and documentation; both members reviewed, tested and can explain all code.

## Files
`app.py` routes | `generator.py` NL->SQL | `validator.py` text safety | `executor.py` read-only run | `explain.py` summary | `db.py` sample DB | `templates/index.html` UI | `tests/` + `test_validator.py` safety tests | `P09_SQL_LoRA_FineTuning.ipynb` fine-tuning + evaluation
