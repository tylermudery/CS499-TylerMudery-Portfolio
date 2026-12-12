---
layout: default
title: Databases
---

[Home](./) | [Software Design](software-design.html) | [Algorithms](algorithms.html) | [Databases](databases.html)

# Databases

**Enhancement Three — Query Design, Indexing, and Access Control**

## Artifact Description

The artifact I selected is my Grazioso Salvare Animal Rescue Dashboard, originally created in CS 340.

The original project used a Python dashboard notebook and a separate CRUD module to retrieve animal shelter records from MongoDB. Users could filter records by rescue profile and explore the results through a table, breed-distribution chart, and map.

I continued using this artifact for the database enhancement after completing improvements to its software architecture and adding a nearest-recorded-location search.

For this milestone, I focused on how the application retrieves, sorts, summarizes, and protects database information.

## Justification for Inclusion

I selected this artifact because it demonstrates how database design decisions affect a working application.

It also connects to my networking career goals by showing how applications communicate with database services, transfer information, and enforce access permissions.

These improvements showcase database query design, aggregation, input validation, access control, testing, and performance analysis.

## Enhancements and Implementation

### Server-Side Pagination

Previously, the dashboard retrieved all matching records and sent them to the browser for paging, sorting, and breed counting.

I improved this design by implementing server-side pagination. MongoDB now returns only the records needed for the selected table page.

The application separately requests the total number of matching records so that the dashboard can display accurate page counts.

### Validated Server-Side Sorting

I added validated server-side sorting. The application accepts only approved sort fields and directions and uses MongoDB’s unique document identifier as a tie-breaker.

This provides consistent ordering when field values are equal, assuming the underlying dataset is unchanged between requests.

Internal document identifiers are removed before records are displayed.

### Database Aggregation

Breed summaries now use a MongoDB aggregation pipeline.

In the normal rescue-profile view, the chart summarizes all matching records rather than only the displayed page.

### Preserving Nearest-Location Search

I preserved a separate candidate-reading path for the nearest-location search so that pagination would not accidentally restrict that algorithm to one page of animals.

The normal view uses database-backed paging and full-profile chart counts. Nearest searching examines the full candidate set and displays a chart of only its returned results.

## Testing and Index Evaluation

### Automated and Manual Testing

The automated suite passed all **70 tests**.

Manual browser checks passed for:

- Pagination
- Sorting
- Profile changes
- Chart totals
- Map selection
- Nearest searching
- Clearing the search

I repeated browser checks after enabling authorization and creating indexes.

### Index Evaluation Method

To evaluate indexing, I collected baseline query execution statistics and repeated the same table queries after creating two indexes.

- One index supports the default stable ordering by animal identifier and document identifier.
- The other supports the animal type, sex, breed, and age conditions used by rescue profiles.

### Query Plan Results

| Table Query | Documents Examined Before Indexes | Documents Examined After Indexes |
|---|---:|---:|
| First All Animals page | 10,000 | 6 |
| Water Rescue | 10,000 | 17 |
| Mountain Rescue | 10,000 | 5 |
| Disaster Rescue | 10,000 | 4 |

For the first All Animals page, the explicit sorting stage was also eliminated.

### Remaining Limitations

The results revealed limitations as well as improvements.

The last All Animals page fetched only four documents but examined **10,000 index keys** to skip earlier entries. This demonstrates a remaining cost of offset pagination.

Rescue-profile queries still required a sorting stage, although they sorted much smaller matching datasets.

These measurements demonstrate reduced document scanning for the selected table queries, not a guaranteed end-to-end dashboard speedup. They do not measure the complete callback, counting, or aggregation workload.

Authorization was also enabled between the baseline and after-index measurements. For that reason, I did not treat the single-run execution times as a controlled timing benchmark.

## Access Control and Security Verification

Initially, the dashboard account reported the read role, but inspection showed that MongoDB authorization was disabled. The assigned role therefore did not actually restrict access.

I addressed this by:

- Creating separate user-administration and collection-specific index-setup accounts
- Verifying their credentials
- Enabling MongoDB authorization
- Keeping the dashboard on its read-only account
- Keeping credentials outside source code

An unauthenticated inspection command was subsequently rejected, and the authenticated dashboard continued to load records.

This verification showed why checking the running configuration is essential. An account’s assigned role alone does not prove that access restrictions are enforced.

## Course Outcome Alignment

This enhancement supports the outcomes I identified in Module One, particularly Outcomes 2, 3, 4, and 5.

### Outcome 2: Technical Communication

I documented query behavior, index choices, test results, and limitations through the README, saved reports, and narrative.

These materials explain both the implementation and the evidence supporting my conclusions.

### Outcome 3: Evaluating Computing Solutions

I evaluated database trade-offs rather than assuming that pagination and indexes eliminate all performance costs.

The query plans showed the benefits of selective indexing and the remaining costs of offset pagination and sorting.

### Outcome 4: Implementation Techniques and Tools

I used Python, PyMongo, MongoDB, Dash, and automated tests to integrate database-backed paging, sorting, and aggregation into an existing application.

### Outcome 5: Security Mindset

I validated query options, kept credentials outside source code, enabled authorization, and separated dashboard access from administrative and index-setup permissions.

### Outcome Coverage and Collaboration

I met the planned implementation goals for this enhancement. My overall outcome-coverage plan remains focused on demonstrating these outcomes across the three enhancements.

Outcome 1 still requires separate evidence of collaboration, such as documented instructor feedback and project decisions. Completing the database features alone does not establish that outcome.

## Reflection and Lessons Learned

### Assigned Permissions Versus Enforced Permissions

The most important lesson from this enhancement was the difference between assigning permissions and enforcing them.

Initially, the dashboard account reported the read role, but MongoDB authorization was disabled. Addressing this required checking configuration, enabling authorization, and verifying both rejected unauthenticated access and successful authenticated dashboard access.

This experience reinforced the importance of checking the running system rather than relying only on account definitions.

### Configuration Troubleshooting

I encountered a configuration problem when the security heading remained commented out while its authorization setting was added beneath it. MongoDB failed to start.

Reviewing the YAML configuration helped me identify and correct the problem.

This strengthened my systematic troubleshooting approach: inspect the configuration and error evidence before making additional changes.

### Preserving Behavior Across Display Modes

Another challenge was preserving correct behavior across two display modes.

The normal view needed database-backed paging and full-profile chart counts, while nearest searching needed the full candidate set and a chart of only its returned results.

Maintaining separate retrieval paths helped preserve the completed algorithm enhancement.

### Professional Growth

Overall, this milestone improved my understanding of database performance, access control, and application integration.

It also strengthened skills relevant to networking:

- Secure service configuration
- Controlled access
- Systematic troubleshooting
- Using measurements to support technical decisions

## Documents and Source Code

- [Download the databases narrative](documents/databases-narrative.docx)
- [View original source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/original)
- [View enhanced source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/enhanced)
- [View the repository](https://github.com/tylermudery/CS499-TylerMudery-Portfolio)

---

[Previous: Algorithms and Data Structures](algorithms.html) | [Return to Home](./)
