---
layout: default
title: Professional Self-Assessment
---

[Home](./) | [Software Design](software-design.html) | [Algorithms](algorithms.html) | [Databases](databases.html)

# Tyler Mudery
## Computer Science ePortfolio

Welcome to my CS 499 capstone ePortfolio. This portfolio presents my development in software design and engineering, algorithms and data structures, databases, and security through enhancements to the Grazioso Salvare animal rescue dashboard.

My career goal is to become a network administrator. The work presented here connects software development with the reliability, troubleshooting, data management, and security practices that support effective IT operations.

---

# Professional Self-Assessment

## Introduction

My computer science education has helped me develop a more systematic approach to solving technical problems. I have learned to examine requirements, break larger problems into manageable tasks, evaluate possible solutions, and communicate the reasoning behind technical decisions.

The CS 499 capstone provided an opportunity to revisit an existing application and evaluate it from several perspectives. Rather than treating a working program as a finished product, I considered how its organization, algorithms, and database interactions could be improved. This process helped me recognize that software quality depends on more than functionality. Maintainability, efficiency, security, and clear documentation also influence whether a solution can be supported over time.

This portfolio uses the Grazioso Salvare dashboard, originally developed in CS 340, to demonstrate that growth. The three enhancement areas provide different views of the same application and show how decisions in one area can affect the others.

## Professional Growth and Technical Communication

One important area of growth has been my ability to explain technical work. Writing enhancement narratives requires more than listing changes. It requires explaining the original problem, the reasons for a chosen approach, the evidence used to evaluate it, and any limitations that remain.

These communication skills are relevant to my goal of becoming a network administrator. Technical professionals must document configurations, explain troubleshooting steps, communicate risks, and make information understandable to people with different levels of technical experience.

Instructor feedback also reinforced the importance of reviewing work critically. Feedback provides an opportunity to identify gaps, clarify claims, and distinguish between a completed improvement and a recommendation for future development.

## Software Design and Engineering

The software design portion of this portfolio focuses on the organization and maintainability of the dashboard. Separating responsibilities such as configuration, database access, application logic, layout, and callbacks makes it easier to understand how an application works and where changes belong.

This work strengthened my understanding of modular design. A change to one part of an application should not require unnecessary changes throughout the entire project. Clear boundaries between components can make troubleshooting more focused and support more effective testing.

I also developed a greater appreciation for error handling and configuration management. Reliable applications need to account for unsuccessful operations and avoid exposing sensitive configuration details. These considerations connect directly to the operational responsibilities of IT professionals.

## Algorithms and Data Structures

The algorithms enhancement examines location-based searching through Haversine distance calculations and a bounded-heap approach to selecting nearby results.

This work helped me connect algorithm selection with practical application requirements. The appropriate approach depends on factors such as the amount of data, the number of results needed, memory use, and the operations performed during a search.

Correctness and performance must be evaluated separately. A fast result is not useful if it is incorrect, and a correct algorithm may still require improvement as the dataset grows. Tests and benchmarks provide evidence for evaluating these concerns, while complexity analysis helps explain expected behavior beyond an individual test run.

This enhancement also reinforced the importance of stating performance claims carefully. Measurements describe a particular test environment, while complexity analysis describes how resource requirements are expected to change as inputs grow.

## Databases and Data Management

The database enhancement focuses on how the dashboard retrieves and presents information. Topics include server-side pagination, sorting, aggregation, indexing, and access controls.

This work helped me understand that application performance depends partly on how effectively the database is used. Retrieving only the information needed for a particular view can reduce unnecessary processing and data transfer. Index selection should reflect actual query patterns rather than assumptions about what might improve performance.

Database design also involves trade-offs. For example, pagination techniques may behave differently as users move farther into a dataset. Recognizing these limitations is important when documenting a solution and identifying opportunities for future improvements.

These concepts are relevant to network administration because databases and applications depend on reliable connectivity, appropriate permissions, secure configuration, and effective monitoring.

## Security and Professional Responsibility

Security is a responsibility across the entire application rather than a feature added at the end. Configuration files, database connections, user permissions, error messages, and published source code can all affect the security of a system.

My approach to this portfolio emphasizes protecting credentials, avoiding sensitive information in public files, and considering whether access is appropriate for the task being performed. Authentication and authorization also need verification; describing a security control is not the same as demonstrating that it works correctly.

Professional responsibility includes presenting evidence honestly. I aim to distinguish between implemented functionality, tested behavior, known limitations, and proposed future work. This helps readers understand what the portfolio demonstrates without overstating its results.

## Connecting the Enhancements

The three enhancement areas are closely related. Software organization affects how easily algorithms and database operations can be tested. Algorithm choices influence application performance. Database queries and indexes affect how efficiently information reaches the dashboard.

Together, these areas show why technical decisions should be evaluated within the larger system. Improving one component is most valuable when the change also supports reliability, maintainability, and the needs of the user.

## Career Goals and Continued Development

My goal is to apply this foundation in a network administration role. Although this portfolio centers on a software application, the underlying practices are relevant to managing IT systems: understanding dependencies, troubleshooting systematically, documenting changes, protecting access, and validating results.

I plan to continue developing my knowledge of networking, operating systems, automation, and security. The capstone has reinforced the importance of continuous learning and of using evidence, rather than assumptions, to evaluate technical solutions.

## Code Review

This retrospective code review examines the original CS 340 Grazioso
Salvare dashboard and its supporting CRUD module. It explains the original
functionality, identifies opportunities for improvement, and discusses
the enhancement plan across software design and engineering, algorithms
and data structures, and databases.

[Watch the Code Review Video](./code%20review.mp4)

---

# Explore the Portfolio

## Software Design and Engineering

This enhancement focuses on application structure, separation of responsibilities, maintainability, error handling, and testing.

[Read the software design enhancement](software-design.html)

[Download the software design narrative](documents/software-design-narrative.docx)

## Algorithms and Data Structures

This enhancement examines Haversine distance calculations, bounded-heap nearest-location searching, correctness, performance, and algorithmic trade-offs.

[Read the algorithms enhancement](algorithms.html)

[Download the algorithms narrative](documents/algorithms-narrative.docx)

## Databases

This enhancement examines pagination, sorting, aggregation, indexing, access controls, and database performance considerations.

[Read the databases enhancement](databases.html)

[Download the databases narrative](documents/databases-narrative.docx)

---

# Source Code and Documents

- [View original source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/original)
- [View enhanced source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/enhanced)
- [Download my professional self-assessment](documents/professional-self-assessment.docx)
- [View the GitHub repository](https://github.com/tylermudery/CS499-TylerMudery-Portfolio)

The original and enhanced source-code folders allow readers to compare the starting artifact with the final capstone work. The enhancement pages provide explanations, reflections, and supporting evidence.

**Application hosting note:** This website presents the portfolio documentation and source-code links. GitHub Pages does not run the Python dashboard or its MongoDB database.
