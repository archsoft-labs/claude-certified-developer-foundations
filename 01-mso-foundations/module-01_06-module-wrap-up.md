# 06 Module Wrap-up

> Source: MSO Foundations - Developer Module 1

**QUIZ · 5 MIN**

Module quiz

Try it now. Here are some multiple-choice questions to test your
understanding of the course so far. Passing this checkpoint requires
answering all 4 questions correctly.

## Question 1

A teammate says two identical prompts must return identical text. What
is the most accurate response?

- **A** — That is true, the model is deterministic.

- **B** — Not necessarily, the model samples each next token from a
  probability distribution, so wording can vary even when both answers
  are correct.

- **C** — That is only true if streaming is off.

- **D** — That is only true on the largest model.

**Correct answer: B.** Sampling makes generation non-deterministic,
which is why tests assert on properties and meaning rather than exact
text.

## Question 2

Which statement best separates model choice from reasoning mode?

- **A** — They are the same setting.

- **B** — Extended thinking is a different model.

- **C** — Model choice picks which member of the family runs; extended
  thinking is a per-call setting that any supporting model can run with
  on or off.

- **D** — Reasoning mode is fixed per account.

**Correct answer: C.** The two levers are independent but can work
together.

## Question 3

A short, well-specified classification task returns the right answer
zero-shot. What does adding three examples most likely do?

- **A** — Improves accuracy substantially.

- **B** — Adds token cost on every call for little or no gain.

- **C** — Changes the model being used.

- **D** — Disables sampling.

**Correct answer: B.** Add examples when the output shape is wrong, not
when zero-shot already works.

## Question 4

You must process thousands of inputs offline at the lowest cost. Which
shape fits?

- **A** — Synchronous calls in a loop.

- **B** — Streaming.

- **C** — Batch submission with polling.

- **D** — A larger context window.

**Correct answer: C.** Batch trades latency for lower per-token cost
and avoids the rate limits a synchronous loop hits.
