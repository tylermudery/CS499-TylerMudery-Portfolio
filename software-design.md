---
layout: default
title: Software Design and Engineering
---

[Home](./) | [Software Design](software-design.html) | [Algorithms](algorithms.html) | [Databases](databases.html)

# Software Design and Engineering

**Enhancement One — Grazioso Salvare Animal Rescue Dashboard**

## Artifact Description

I selected the Grazioso Salvare animal rescue dashboard that I created in CS 340. The application uses Python, Dash, and MongoDB to display animal shelter records. Users can filter animals by rescue category, view breed counts, and select an animal to see its recorded location on a map.

For this enhancement, I focused on making the code easier to organize, test, and maintain while preserving the dashboard’s main features.

## Why I Selected This Artifact

I selected this project because it combines database access, application rules, and an interactive interface. It shows my ability to build a working application and improve its design.

The dashboard also provided an opportunity to move beyond adding features and examine the structure supporting them. Improving that structure made the application easier to understand and provided a foundation for the later algorithm and database enhancements.

## Enhancements and Implementation

### Modular Organization

I separated the code into modules for:

- Configuration
- Database access
- Service rules
- Layout
- Callbacks

Each module has a clear purpose, making problems easier to find and changes easier to manage.

### Separation of Services and Database Access

I separated the service layer from the database connection. This allowed me to test application behavior with a simulated database instead of requiring a live MongoDB server.

This separation made it possible to evaluate application rules independently from database availability and configuration.

### Validation and Error Handling

Other improvements included:

- Checking rescue-profile selections
- Validating coordinates
- Preparing records for display
- Handling missing data
- Handling empty results
- Testing service error handling

### Documentation

I added a README with setup instructions, testing commands, and known limitations. This documentation helps another person understand how to install, run, and evaluate the application.

## Testing and Results

All **19 automated tests passed** in a clean **Python 3.13** environment.

The tests covered:

- Rescue rules
- Record preparation
- Coordinate validation
- Chart helpers
- Map helpers
- Service error handling

These results support the behavior covered by the automated suite. They do not establish that every browser interaction or live database security control works correctly; those areas require separate checks.

## Course Outcome Alignment

### Software Engineering Practices

This enhancement supports the software engineering outcome by applying modular design, automated testing, and clear separation of responsibilities. These practices make the application easier to maintain and improve.

### Technical Communication

The README supports the communication outcome by explaining how another person can install, run, and test the project.

### Evaluation of Design Choices

The work supports evaluating design choices and their trade-offs. Using more modules adds some organizational complexity, but it makes the code easier to understand and test.

### Security Mindset

The project shows progress toward a security mindset through input validation and keeping credentials out of source code.

At this enhancement stage, MongoDB access control was disabled in the local development setup. Authentication and authorization therefore needed to be enabled and verified before the deployment could be described as enforcing database access restrictions.

The later [database enhancement](databases.html) documents how I addressed this limitation.

## Reflection and Lessons Learned

I learned that a working dashboard is only one part of good software. Clear organization, useful documentation, and repeatable tests are also important.

One challenge was a crash during a pandas date-handling test in the Python 3.15 environment. I ran the failing test separately to locate the crash, then created a clean Python 3.13 environment. All 19 tests passed there.

The exact cause of the earlier crash was not confirmed, but the experience taught me to check the environment before changing application code.

I also learned to recognize the limits of unit testing. Passing tests does not prove that live database authentication or every browser feature works correctly. Those areas need separate checks.

Overall, this enhancement helped me move beyond adding features. It taught me how to improve existing software so it is easier to understand, test, and maintain.

## Documents and Source Code

- [Download the software design narrative](documents/software-design-narrative.docx)
- [View original source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/original)
- [View enhanced source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/enhanced)
- [View the repository](https://github.com/tylermudery/CS499-TylerMudery-Portfolio)

---

[Return to Home](./) | [Next: Algorithms and Data Structures](algorithms.html)
