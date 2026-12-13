# 🗺️ Team Blueprint (print one per team)

> Module 13 · Day 2 · Designed by **Engr Usman Hasan**

**Team:** ____________________   **Option:** ☐ A Farm Order Desk  ☐ B Admissions  ☐ C Social media

| # | Question | Your answer |
|---|---|---|
| 1 | **The job:** what comes IN, what goes OUT? | |
| 2 | **Roles:** each agent's name + its ONE job | 1. <br>2. <br>3. <br>4. |
| 3 | **Tools:** which agent gets which tool? | |
| 4 | **Pattern:** sequential / supervisor / router / parallel / reviewer loop / handoff | |
| 5 | **Shared state:** what goes on the whiteboard (state keys)? | |
| 6 | **Stop rules:** max turns? max drafts? recursion_limit? | |
| 7 | **Human check:** which step needs a human YES? | |

**Draw your graph here** (boxes = agents, arrows = who passes work to whom):

&nbsp;

&nbsp;

&nbsp;

**Does it really need a team?** ☐ Yes ☐ No, one agent is enough. Why? ______________________

---
Example (Option A): Intake → [Inventory + Pricing + Delivery in parallel] → Writer ⇄ Checker (max 3 drafts) → Manager (human YES) · state: message, order, notes, reply, feedback, drafts, approved, status.
