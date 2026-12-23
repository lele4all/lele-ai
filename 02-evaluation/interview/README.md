# Interview preparation — Evaluation

Ten questions about measuring software that uses language models, from junior to senior roles. For each one: what a good answer shows, a
common wrong answer, and likely follow-ups.

Answer out loud before you read. Interviewers want to hear how you decide with imperfect numbers, not the names of evaluation tools.

| # | Question | Level |
| --- | --- | --- |
| 1 | [Why not only unit tests?](#1-why-are-unit-tests-not-enough-for-an-ai-feature) | 00 |
| 2 | [Starting from nothing](#2-you-have-an-ai-feature-and-no-evaluation-where-do-you-start) | 01 |
| 3 | [Grading free text](#3-how-do-you-grade-an-answer-that-is-worded-differently-every-time) | 01 |
| 4 | [85% against 80%](#4-the-new-prompt-scores-85-and-the-old-one-80-do-you-release-it) | 01 |
| 5 | [Invented answers](#5-how-do-you-measure-if-an-assistant-invents-answers) | 01 |
| 6 | [Models as judges](#6-when-would-you-let-a-model-grade-another-model) | 02 |
| 7 | [CI](#7-what-do-you-run-on-every-pull-request-and-what-on-a-schedule) | 02 |
| 8 | [Thresholds](#8-how-do-you-choose-a-score-threshold) | 02 |
| 9 | [A high score and unhappy users](#9-the-score-is-high-and-the-users-complain-what-happened) | 02 |
| 10 | [A new model](#10-the-provider-will-retire-your-model-in-two-months-what-do-you-do) | 02 |

## 1. Why are unit tests not enough for an AI feature?

**A good answer:** they are still needed, for the code around the model: messages, parsing, rules, and failures. But the model's answers
vary, and they are right for some inputs and wrong for others. That needs a score over many questions, from the real model. So use two
layers: fast tests with a fake on each change, and an evaluation with the real model less often.

**Common wrong answer:** "AI cannot be tested, because the output is random." The output varies, and its quality can be measured.

**Follow-ups:** What does a green test with a fake prove? (That your code works if the model answers like that.) What do you test at the
limits? (Empty replies, invalid JSON, a cut answer, and a refusal.)

## 2. You have an AI feature and no evaluation. Where do you start?

**A good answer:** collect 20 to 30 real or realistic questions, including difficult ones and ones the feature must not answer. Write what
a correct answer needs, before reading any output. Grade with simple rules, run the current version several times, and save that baseline.
Then add each new mistake as a case.

**Common wrong answer:** "Choose an evaluation platform." The tool is not the difficult part. The cases and the expected answers are.

**Follow-ups:** May a model write the cases? (Yes, if a person checks each one.) What do you do with personal data in real questions?
(Remove it before you save them.)

## 3. How do you grade an answer that is worded differently every time?

**A good answer:** check what must be true, not the whole text: a number, a name, the first word, the length, or a valid schema. When only
the meaning decides, use a judge that you tested, or a person. Changing the output helps too: a category or a JSON field is easier to
grade than a paragraph.

**Common wrong answer:** "Compare the similarity with the expected text." "Returns are accepted" and "Returns are not accepted" are very
similar texts.

**Follow-ups:** How do you know that your rules are right? (Read some passes and some failures. In one lesson, a rule rejected `50.00`
because it searched for `50`.) What do you do after you change a rule? (Grade the saved answers of both versions again.)

## 4. The new prompt scores 85% and the old one 80%. Do you release it?

**A good answer:** I ask how many cases and how many runs. With 20 cases, 5 points is one case. I compare case by case, estimate how
often luck gives such a difference, and read the regressions: a new mistake about refunds may weigh more than three better greetings. I
also check the cost and the time. If the result is not clear, I add cases.

**Common wrong answer:** "Yes, it is higher." The same prompt can move that much between two runs.

**Follow-ups:** Does a small probability of luck mean that the improvement is important? (No. It can be real and too small to matter.)
What if you tried 20 prompts? (The best may have won by luck. Confirm it on questions that you did not use.)

## 5. How do you measure if an assistant invents answers?

**A good answer:** with questions that the documents do not answer, where the only correct reply is "I don't know". Report them separately,
because a good total can hide them. In the lessons, the first prompt found 100% of the facts and refused 0% of the unanswerable questions.
Also check for the opposite: an assistant that refuses too much is safe and useless.

**Common wrong answer:** "We tell it in the prompt not to invent." It helps, and only a measurement says how much.

**Follow-ups:** Which mistake is worse, inventing or refusing? (It depends on the cost: for a refund rule, inventing.) How would you
check claims in a long answer? (Split it into claims, and look for each one in the sources.)

## 6. When would you let a model grade another model?

**A good answer:** when no rule can decide and there are too many answers for people. First I test the judge with answers labelled by
people, and I count false alarms and misses separately. I give it one clear question, the evidence, and a fixed output format. I keep the
judge the same between versions, and I check its grades again from time to time.

**Common wrong answer:** "Always. A larger model is a reliable judge." It can prefer long answers, the first of two answers, or answers
from its own family.

**Follow-ups:** The judge agrees with people in 90% of the cases. Is that good? (Not if 90% of the answers are good: accepting everything
gives the same.) What if it rejects every "I don't know"? (It punishes the honest prompt, so grade those with a rule.)

## 7. What do you run on every pull request, and what on a schedule?

**A good answer:** on a pull request, tests with fakes and recorded answers: seconds, free, and always the same. On a schedule, and before
a prompt or model changes, the evaluation with the real model. I say what this costs: a drop in quality can be found days later. If the
feature is critical, a small evaluation can run on the pull requests that change prompts.

**Common wrong answer:** "Everything on every push." It is slow, it costs money, and random failures teach people to ignore the results.

**Follow-ups:** How do recorded answers become dangerous? (When the prompt changes and the recording does not. Use the complete messages as
the key.) How do you keep the cost under control? (Fewer cases, a spending limit, and only when relevant files change.)

## 8. How do you choose a score threshold?

**A good answer:** from measurements. I run the current version several times, look at the lowest normal result, and set the limit a little
below it. Then I check that a version I know is worse fails. I set separate limits for important groups, and I list questions that must
always pass.

**Common wrong answer:** "95%, because we want quality." If the feature is at 80%, the job is always red, and nobody reads it.

**Follow-ups:** The job failed. Do you run it again? (First I read the answers.) When do you raise the threshold? (After an improvement
that stays over several runs.)

## 9. The score is high and the users complain. What happened?

**A good answer:** the evaluation measures something different from what users need. Perhaps the cases are too easy or old, the rules accept
wrong answers, or the problem is not in the answer: it is slow, or it answers a question that nobody asked. I read real conversations,
add those cases, and check that the score then falls. An evaluation that never surprises you has stopped helping.

**Common wrong answer:** "The users are using it wrong."

**Follow-ups:** What do you measure after the release? (Time, cost, errors, how often a person takes over, and a sample of answers read by
people.) Can users' ratings replace the evaluation? (No. Few people rate, and they often like a confident wrong answer.)

## 10. The provider will retire your model in two months. What do you do?

**A good answer:** I run the same evaluation on the candidates, several times, with the same rules. I compare by kind, the regressions, the
time, and the cost. I may need to adapt the prompt, so I keep some cases apart for the final check. Then I release to a small part of the
traffic, with a way back.

**Common wrong answer:** "Change the model name. The new one is better." Better on average can be worse for your task.

**Follow-ups:** What if you have no evaluation? (The two months start with building one, while the old model can still give the baseline.)
How does this change your design? (The model is configuration, and the evaluation is part of the product.)
