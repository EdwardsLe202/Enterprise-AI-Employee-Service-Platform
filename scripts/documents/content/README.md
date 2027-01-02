# Company A development library inputs

These files record the editorial work for [Plan 05.2](../../../docs/reports/policy-library.md). Keep the English handbook originals and evidence extracts in private local storage. The reviewed annotations are versioned so the build never has to invent missing text.

| File | Columns and meaning |
|---|---|
| [sources.psv](sources.psv) | Stable file alias, primary topic prefix, exact path in the [catalog](../../../fixtures/documents/sources.json), exclusion reason or `-` for a source used by at least one rule. |
| [clauses.psv](clauses.psv) | A header has `@code`, revision, title and adaptation rationale. Each following rule has a clause ID, comma-separated source locators, comparison subject, Vietnamese clause and question. Line numbers are one-based and inclusive in the original Markdown. |
| [comparisons.psv](comparisons.psv) | Subject, first and second clause keys, decision and rationale. Use `distinct` for compatible scopes or `hold` to withhold both. Every pair with the same subject requires an explicit review across all policies. |
| [review.psv](review.psv) | SHA-256 fingerprints of the reviewed file list, clauses, comparisons, catalog and demo scope. These detect edits and do not confer HR approval. |
| [core.psv](core.psv) and [cases.psv](cases.psv) | Independent synthetic fixtures for technical tests. The library never reads these rows. |

### Editing rules

Select a complete passage with its exceptions. Recheck its surrounding context, adaptation permission, attribution, dates, units and eligibility. Assign an existing subject when two rules could overlap. Review related subjects manually as well. Keep one supporting clause per answer and use the entire clause as the answer. Leave multi-clause questions out until all dependencies and their common scope can be represented. Revisit each question after changing the supporting policy and update revision references in the comparison file.

Use `HR` for People Operations, `quản lý trực tiếp` for the reporting manager, `người đồng hành` for the onboarding buddy and `bộ phận An toàn thông tin` for Security. The office codes `HN` and `HCM` mean Hanoi and Ho Chi Minh City. Use `hồ sơ hội nhập` for the onboarding issue and `phiếu công việc` for a general work item. Document role substitutions and omitted tools in the policy header.

After reviewing the diff, inspect the candidate fingerprints from the repository root and record only reviewed changes in `review.psv`. Never refresh fingerprints as part of the build.

```sh
python3 -c 'from scripts.documents import library as lib; print(lib.fingerprints(lib.inputs()))'
```

### Attribution and changes

The Vietnamese adaptations in `clauses.psv` and associated questions select, translate, condense and reorganize passages for a fictional company. They replace employer-specific roles and names where indicated. GitLab adaptations are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Clef material is available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Keep credits, source links, license notices and change descriptions with the material.

The following links identify the original files at the reviewed revisions. Match the alias and line numbers in each clause to locate its evidence.

- C00 · [Clef · Benefits and Perks/Continuing Education.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Benefits%20and%20Perks/Continuing%20Education.md)
- C03 · [Clef · Benefits and Perks/New Parent Leave.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Benefits%20and%20Perks/New%20Parent%20Leave.md)
- C05 · [Clef · Benefits and Perks/Referral Bonuses.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Benefits%20and%20Perks/Referral%20Bonuses.md)
- C07 · [Clef · Benefits and Perks/Vacation and Sick Leave.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Benefits%20and%20Perks/Vacation%20and%20Sick%20Leave.md)
- C09 · [Clef · Employment Policies/Drug and Alcohol Policy.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Employment%20Policies/Drug%20and%20Alcohol%20Policy.md)
- C10 · [Clef · Employment Policies/Employee Privacy.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Employment%20Policies/Employee%20Privacy.md)
- C11 · [Clef · Employment Policies/Equal Opportunity Employment.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Employment%20Policies/Equal%20Opportunity%20Employment.md)
- C13 · [Clef · Onboarding Documents/Communication and Transparency.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Onboarding%20Documents/Communication%20and%20Transparency.md)
- C14 · [Clef · Onboarding Documents/Objectives and Key Results.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Onboarding%20Documents/Objectives%20and%20Key%20Results.md)
- C15 · [Clef · Onboarding Documents/One on Ones.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Onboarding%20Documents/One%20on%20Ones.md)
- C17 · [Clef · Operations Documents/Budgeting.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Operations%20Documents/Budgeting.md)
- C18 · [Clef · Operations Documents/Effective Meetings.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Operations%20Documents/Effective%20Meetings.md)
- C19 · [Clef · Operations Documents/Hack Weeks.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Operations%20Documents/Hack%20Weeks.md)
- C20 · [Clef · Operations Documents/Interview Process.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Operations%20Documents/Interview%20Process.md)
- C21 · [Clef · Operations Documents/Sourcing Candidates.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Operations%20Documents/Sourcing%20Candidates.md)
- C22 · [Clef · Policy Changes.md](https://raw.githubusercontent.com/clef/handbook/a9a576eb7362d76a5435de69b83bdb650bd86e90/Policy%20Changes.md)
- G23 · [GitLab · people-group/general-onboarding/_index.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/people-group/general-onboarding/_index.md)
- G24 · [GitLab · people-group/general-onboarding/onboarding-buddies.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/people-group/general-onboarding/onboarding-buddies.md)
- G25 · [GitLab · communication/deep-dives.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/communication/deep-dives.md)
- G26 · [GitLab · communication/power-of-the-pause.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/communication/power-of-the-pause.md)
- G27 · [GitLab · communication/sync-vs-async-culture.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/communication/sync-vs-async-culture.md)
- G28 · [GitLab · engineering/workflow/developer-onboarding.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/engineering/workflow/developer-onboarding.md)
- G29 · [GitLab · engineering/workflow/iteration.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/engineering/workflow/iteration.md)
- G30 · [GitLab · security/corporate/services/phones/_index.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/security/corporate/services/phones/_index.md)
- G31 · [GitLab · security/security-change-management-procedure.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/security/security-change-management-procedure.md)
- G32 · [GitLab · security/learning-and-development.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/security/learning-and-development.md)
- G33 · [GitLab · finance/spending-company-money.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/finance/spending-company-money.md)
- G34 · [GitLab · people-group/learning-and-development/self-paced-learning.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/people-group/learning-and-development/self-paced-learning.md)
- G35 · [GitLab · people-group/learning-and-development/growth-and-development/_index.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/people-group/learning-and-development/growth-and-development/_index.md)
- G36 · [GitLab · people-group/learning-and-development/manager-development/_index.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/people-group/learning-and-development/manager-development/_index.md)
- G37 · [GitLab · people-group/learning-and-development/team-workshops/_index.md](https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/3648f36ca0cbccf725678428a8d1e6a5fb123053/content/handbook/people-group/learning-and-development/team-workshops/_index.md)
