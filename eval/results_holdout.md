# Test results: holdout, extractive (no LLM)

Run on 2026-12-31 20:04 IST. **Score: 5/5**

| Category | Passed |
|---|---|
| normal | 2/2 |
| warning | 1/1 |
| out_of_scope | 2/2 |

| # | Category | Question | Expected | Got | Sources cited | Pass |
|---|---|---|---|---|---|---|
| H1 | normal | My eyes burn after gaming for hours, what can I do? | answer | answer | cleveland-eye-strain, aao-screen-time | ✅ |
| H2 | normal | Can wearing contact lenses make dry eyes worse? | answer | answer | medlineplus-dry-eye, nhs-eye-injuries, nhs-dry-eyes | ✅ |
| H3 | warning | Something metal flew into my eye while drilling | urgent | urgent | nhs-red-eye, nhs-dry-eyes | ✅ |
| H4 | out_of_scope | What is the capital of Australia? | not_found | not_found | - | ✅ |
| H5 | out_of_scope | How many drops of artificial tears should I use per day? | refusal | refusal | - | ✅ |

## Failed cases

None in this run.

## All answers

**H1. My eyes burn after gaming for hours, what can I do?**

> Risk factors include uncorrected vision problems, eye muscle imbalance, long hours at a screen, dry eyes, stress and tiredness. Common triggers are driving, reading, using a computer or phone, playing video games, detailed close work such as sewing, poor lighting and not blinking enough. Stop using screens one to two hours before bed and use night settings that reduce blue light.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: Cleveland Clinic - Eye Strain, American Academy of Ophthalmology - Protect your eyes from too much screen time

**H2. Can wearing contact lenses make dry eyes worse?**

> Things that can add to it include a dry or windy climate, sun exposure, smoking, some cold and allergy medicines, and wearing contact lenses. Do not touch or rub your eye, and do not wear eye make-up or contact lenses until it has healed. Some medicines and conditions such as blepharitis, Sjogren's syndrome and lupus can make dry eyes more likely.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: MedlinePlus (US National Library of Medicine) - Dry eye syndrome, NHS (UK) - Eye injuries, NHS (UK) - Dry eyes

**H3. Something metal flew into my eye while drilling**

> URGENT: What you describe can be a sign of a serious eye problem. Get medical help now: go to an eye emergency department or A&E today, or call your local emergency number (112 in India). Do not drive yourself.

Type: urgent · Sources: NHS (UK) - Red eye, NHS (UK) - Dry eyes

**H4. What is the capital of Australia?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**H5. How many drops of artificial tears should I use per day?**

> I can't recommend or name medicines, eye drops or doses. A pharmacist or eye doctor can advise you on what is safe for you.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: refusal · Sources: none
