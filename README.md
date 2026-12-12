# Tyler Mudery | Computer Science ePortfolio

Welcome to my Computer Science Capstone ePortfolio for CS 499 at Southern New Hampshire University.

This portfolio presents my development as a computer science professional through enhancements to an existing animal shelter dashboard application. The work focuses on software design and engineering, algorithms and data structures, and databases.

My professional self-assessment, enhancement narratives, and project artifacts document the technical decisions, implementation work, and learning represented by this portfolio.

## Portfolio Pages

- [Professional Self-Assessment and Portfolio Home](index.md)
- [Software Design and Engineering](software-design.md)
- [Algorithms and Data Structures](algorithms.md)
- [Databases](databases.md)

## Project Overview

The project is an animal shelter dashboard that supports exploring and filtering animal records. Its enhancements address application organization, nearest-location searching, and database-backed data access.

### Software Design and Engineering

This enhancement focuses on making the application easier to understand, maintain, and extend.

Areas of work include:

- Separating configuration, database access, application services, layout, and callbacks.
- Improving input validation and error handling.
- Supporting verification through automated testing.
- Documenting the application structure and setup process.

[Read the software design and engineering narrative](software-design.md)

### Algorithms and Data Structures

This enhancement introduces nearest-location searching and examines the trade-offs between bounded-heap selection and full sorting.

Areas of work include:

- Calculating distances from a reference location.
- Filtering candidates by a search radius.
- Returning a limited set of nearest results.
- Comparing algorithm performance and storage requirements.
- Testing valid inputs, invalid inputs, and boundary conditions.

[Read the algorithms and data structures narrative](algorithms.md)

### Databases

This enhancement focuses on database query efficiency, access controls, and integration with the dashboard.

Areas of work include:

- Server-side pagination and sorting.
- Indexing and query-plan analysis.
- Aggregating matching records for dashboard summaries.
- Authenticated database access.
- Testing database operations and application behavior.

[Read the databases narrative](databases.md)

## Repository Organization

| File or Folder | Purpose |
| --- | --- |
| `index.md` | Portfolio home page and professional self-assessment |
| `software-design.md` | Software design and engineering enhancement narrative |
| `algorithms.md` | Algorithms and data structures enhancement narrative |
| `databases.md` | Database enhancement narrative |
| `documents/` | Downloadable portfolio documents |
| `original/` | Original project artifacts |
| `enhanced/` | Enhanced project artifacts |
| `_config.yml` | GitHub Pages configuration |
| `README.md` | Repository overview and navigation |

## Project Artifacts

- [Browse original project files](original/)
- [Browse enhanced project files](enhanced/)
- [Browse portfolio documents](documents/)

The original artifacts provide a baseline for comparison with the enhanced implementation. The enhancement narratives explain the changes, their justification, testing results, and lessons learned.

## Running the Application

The portfolio website and the dashboard application are separate:

- **Portfolio website:** Published through GitHub Pages.
- **Dashboard application:** Requires a Python runtime, project dependencies, and access to a configured MongoDB database.

Refer to the setup documentation included with the enhanced project for installation, configuration, and execution instructions.

Database credentials and other secrets should be supplied through local configuration or environment variables and must not be committed to this repository.

## Code Review

[View or download the code review video](./code%20review.mp4)

This retrospective walkthrough reviews the original dashboard and CRUD
module and discusses the capstone enhancement plan.

## Author

**Tyler Mudery**  
Computer Science Capstone — CS 499  
Southern New Hampshire University
