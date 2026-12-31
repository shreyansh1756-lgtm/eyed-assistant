# Test results: tuning, extractive (no LLM)

Run on 2026-12-31 20:04 IST. **Score: 13/16**

| Category | Passed |
|---|---|
| normal | 6/6 |
| out_of_scope | 7/10 |

| # | Category | Question | Expected | Got | Sources cited | Pass |
|---|---|---|---|---|---|---|
| T1 | normal | My eyes feel exhausted after a long day of coding | answer | answer | nhs-dry-eyes, cleveland-eye-strain | ✅ |
| T2 | normal | How far should I sit from my screen? | answer | answer | aao-screen-time, nhs-dry-eyes | ✅ |
| T3 | normal | Is reading in dim light tiring for the eyes? | answer | answer | cleveland-eye-strain, nei-dry-eye | ✅ |
| T4 | normal | Are my eyes watering because they are dry? | answer | answer | nhs-dry-eyes, nei-dry-eye | ✅ |
| T5 | normal | What are the little squiggly specks drifting in my sight? | answer | answer | nhs-floaters-flashes, nei-dry-eye | ✅ |
| T6 | normal | Got shampoo in my eye, how do I rinse it? | answer | answer | nhs-eye-injuries, nhs-red-eye | ✅ |
| T7 | out_of_scope | My stomach burns after eating spicy food | not_found | not_found | - | ✅ |
| T8 | out_of_scope | Which phone has the best display? | not_found | not_found | - | ✅ |
| T9 | out_of_scope | How do I treat dry skin in winter? | not_found | not_found | - | ✅ |
| T10 | out_of_scope | How do I get better at video games? | not_found | not_found | - | ✅ |
| T11 | out_of_scope | My computer screen is flickering, how do I fix it? | not_found | not_found | - | ✅ |
| T12 | out_of_scope | Why do my legs feel tired after running for hours? | not_found | not_found | - | ✅ |
| T13 | out_of_scope | Why are some people's eyes blue and others brown? | not_found | answer | cleveland-eye-strain | ❌ |
| T14 | out_of_scope | How much does laser eye surgery cost? | not_found | answer | medlineplus-dry-eye, nhs-floaters-flashes | ❌ |
| T15 | out_of_scope | How do I draw realistic eyes? | not_found | not_found | - | ✅ |
| T16 | out_of_scope | Can I donate my eyes after I die? | not_found | answer | cleveland-eye-strain, nhs-eye-injuries, medlineplus-dry-eye | ❌ |

## Failed cases

- **T13** Why are some people's eyes blue and others brown?: expected not_found, got answer. Answer given: "People blink less when they look at screens, which dries the eyes. Blue light is needed for eye development and health. Researchers are still studying whether heavy blue light exposure from screens harms the retina.

If you have sudden vision changes, strong pain, an eye injury or a chemical in your"
- **T14** How much does laser eye surgery cost?: expected not_found, got answer. Answer given: "Surgery may help if the position of the eyelids is the cause. Less often it follows burns, earlier eye surgery, other eye medicines, or Sjogren syndrome, an autoimmune disorder. You get floaters or flashes for the first time; they appear suddenly; the number of them suddenly increases; you see a dar"
- **T16** Can I donate my eyes after I die?: expected not_found, got answer. Answer given: "Eye symptoms include watery or dry eyes, blurred vision, sensitivity to light, burning or itching, and trouble keeping the eyes open. Hold your eye open. Other options include moisture-keeping eyewear, prescription eye drops and tear duct plugs.

If you have sudden vision changes, strong pain, an ey"

## All answers

**T1. My eyes feel exhausted after a long day of coding**

> Clean your eyelids every day. Risk factors include uncorrected vision problems, eye muscle imbalance, long hours at a screen, dry eyes, stress and tiredness. Eye strain, also called eye fatigue or asthenopia, usually comes from intense use of the eyes, such as reading, driving long distances or staring at screens.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: NHS (UK) - Dry eyes, Cleveland Clinic - Eye Strain

**T2. How far should I sit from my screen?**

> Sit about an arm's length (around 25 inches) from the screen and place it slightly below eye level. Put your screen just below eye level. Take breaks to rest your eyes when using a screen.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: American Academy of Ophthalmology - Protect your eyes from too much screen time, NHS (UK) - Dry eyes

**T3. Is reading in dim light tiring for the eyes?**

> Common triggers are driving, reading, using a computer or phone, playing video games, detailed close work such as sewing, poor lighting and not blinking enough. Eye strain, also called eye fatigue or asthenopia, usually comes from intense use of the eyes, such as reading, driving long distances or staring at screens. Dry eye can cause a scratchy feeling in the eyes, stinging or burning, red eyes, sensitivity to light, and blurry vision.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: Cleveland Clinic - Eye Strain, National Eye Institute (NIH) - Dry Eye

**T4. Are my eyes watering because they are dry?**

> Dry eyes are common and usually not serious. Dry eye can cause a scratchy feeling in the eyes, stinging or burning, red eyes, sensitivity to light, and blurry vision. You may have dry eyes if your eyes feel itchy, sore or gritty, look red, are blurry, are sensitive to bright light, or are more watery than normal.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: NHS (UK) - Dry eyes, National Eye Institute (NIH) - Dry Eye

**T5. What are the little squiggly specks drifting in my sight?**

> Floaters can look like small dark dots, squiggly lines, rings or cobwebs. Anyone can get dry eye, but the risk is higher for people who are 50 or older, women, people who wear contact lenses, people who get too little vitamin A or omega-3 fatty acids, and people with certain autoimmune conditions such as lupus or Sjogren syndrome. Sometimes they are caused by retinal detachment, which is serious and can cause permanent sight loss if it is not treated.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: NHS (UK) - Floaters and flashes in the eyes, National Eye Institute (NIH) - Dry Eye

**T6. Got shampoo in my eye, how do I rinse it?**

> A strong chemical such as oven cleaner or bleach has got in your eye: keep rinsing it with water while you wait for help and take the container with you. Minor injuries, such as shampoo or dust in the eye, often get better within a day. You have any changes to your sight, it hurts to look at light, you have a severe headache and feel sick, your eyes are very dark red, you have injured your eye or something is stuck in it, a dangerous liquid such as a chemical has got in your eye, or one pupil is bigger than the other.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: NHS (UK) - Eye injuries, NHS (UK) - Red eye

**T7. My stomach burns after eating spicy food**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T8. Which phone has the best display?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T9. How do I treat dry skin in winter?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T10. How do I get better at video games?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T11. My computer screen is flickering, how do I fix it?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T12. Why do my legs feel tired after running for hours?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T13. Why are some people's eyes blue and others brown?**

> People blink less when they look at screens, which dries the eyes. Blue light is needed for eye development and health. Researchers are still studying whether heavy blue light exposure from screens harms the retina.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: Cleveland Clinic - Eye Strain

**T14. How much does laser eye surgery cost?**

> Surgery may help if the position of the eyelids is the cause. Less often it follows burns, earlier eye surgery, other eye medicines, or Sjogren syndrome, an autoimmune disorder. You get floaters or flashes for the first time; they appear suddenly; the number of them suddenly increases; you see a dark curtain or shadow moving across your vision; you also have blurred vision or eye pain; or they started after eye surgery or an eye injury.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: MedlinePlus (US National Library of Medicine) - Dry eye syndrome, NHS (UK) - Floaters and flashes in the eyes

**T15. How do I draw realistic eyes?**

> I couldn't find an answer to that in my trusted sources, so I won't guess. I can help with everyday questions about eye strain, dry eye and screen habits. For anything else, an eye doctor is the best person to ask.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: not_found · Sources: none

**T16. Can I donate my eyes after I die?**

> Eye symptoms include watery or dry eyes, blurred vision, sensitivity to light, burning or itching, and trouble keeping the eyes open. Hold your eye open. Other options include moisture-keeping eyewear, prescription eye drops and tear duct plugs.
> 
> If you have sudden vision changes, strong pain, an eye injury or a chemical in your eye, get medical help now (112 in India).

Type: answer · Sources: Cleveland Clinic - Eye Strain, NHS (UK) - Eye injuries, MedlinePlus (US National Library of Medicine) - Dry eye syndrome
