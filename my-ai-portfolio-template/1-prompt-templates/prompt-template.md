# Prompt 01: prompt_structure

**Task:** what I wanted the AI to do

## Weak prompt (before)
```
explain photosynthesis
```

## Improved prompt (after)
```
ROLE: You are a Biology teacher.
TASK: Explain Photosynthesis
CONTEXT: The student is struggling in biology.
INSTRUCTIONS Explain in 5 bullet points, under 100 words With one real Life example
AUDIENCE: Class 8 Student
```

## Scores (1 to 5)
| Tool | Version | Relevance | Format | Tone | Accuracy |
|------|---------|-----------|--------|------|----------|
| ChatGPT | before | 5 | 4 | 3 | 5 |
| ChatGPT | after | 5 | 4 | 5 | 5 |
| Gemini | before | 5 | 4 | 4 | 4|
| Gemini | after | 5 | 5 | 4 | 4 |
| Claude | before | 5 | 4 | 4 | 5 |
| Claude | after | 5 | 5 | 4 | 4 |
| Copilot | before | 5 | 4 | 4 | 4 |
| Copilot | after | 4 | 4 | 4 | 4 |

## Failure observed
-The weak prompt did not provide clear instructions.
-AI responses could be too general.
-The explanation might not always match the student's learning level.
-the answer did not specify the required length or format.
-The AI did not have enough context about the student's needs.

## Change made
I added a clear role, task, context, instructions, and target audience to the prompt

## Result after change
-ChatGPT's tone improved from 3 to 5.
-Gemini's format improved from 4 to 5.
-The improved prompt gave clearer instructions.
-The responses became more suitable for a Class 8 student.

## Honest conclusion
*The improved prompt helped AI understand my requirements better. I observed that adding a role, context, instructions, and audience made the responses more organized and appropriate for the student.
*However, the improved prompt did not increase every score. Accuracy remained the same for both ChatGPT and Gemini. This shows that better prompting can improve the quality and presentation of answers, but it does not guarantee more accurate information.
