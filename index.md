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

My experience in the Computer Science program has strengthened my ability to approach technical problems systematically, develop maintainable solutions, and verify that systems behave as intended. Building my ePortfolio has helped me connect these skills to my professional goal of becoming a network administrator. Although my selected artifact focuses on application development and databases, the underlying responsibilities closely relate to network administration: managing configuration, controlling access, diagnosing failures, evaluating performance, and documenting technical decisions. I want to bring a security-conscious, evidence-based approach to maintaining reliable systems.

## Professional Growth Through Coursework

Throughout the program, I gained experience translating requirements into software that addresses user needs. Outside my portfolio artifact, I developed a weight-tracking application that allows users to record their weight, set goals, and receive text notifications when they reach those goals. Setting up the SMS notifications was a particular challenge. This feature helped me recognize that an application’s reliability depends not only on its main functionality but also on whether supporting features work as intended. It reinforced the importance of investigating configuration and integration issues rather than assuming that every problem comes from the same part of the application.

In CS 465, Full Stack Development, I am building a travel website. The course involves developing a full-stack application, creating a database, and writing the code that connects the application to that database. This ongoing project is broadening my understanding of how an application’s interface, server-side behavior, and data storage work together. It also provides another perspective on troubleshooting: a problem visible to the user may originate in a different layer of the system.

Together, these projects have helped me look beyond individual functions and consider the dependencies that support an application. This perspective is relevant to network administration, where reliable services depend on correctly configured components working together.

## Technical Communication and Feedback

Developing this portfolio strengthened my ability to explain technical decisions to different audiences. My enhancement narratives communicate what changed, why those changes mattered, and how I evaluated the results. For technical readers, I provide implementation details and testing evidence. For less technical readers, I explain practical benefits, such as clearer organization, more useful search results, and stronger access controls. My code review video provides an additional way to communicate the original application’s behavior and the reasoning behind the enhancement plan.

Instructor feedback has been my primary source of external review. It has helped me recognize strengths, identify limitations, and consider alternatives that I might otherwise overlook. For example, feedback on my algorithms enhancement identified opportunities to improve the explanation of computational complexity and discuss database-level geospatial indexing. Feedback on the database enhancement encouraged further consideration of cursor-based pagination.

These experiences have reinforced the importance of listening carefully, explaining technical reasoning, and acknowledging where a solution can improve. However, receiving instructor feedback is not equivalent to working on a development team. Building experience with shared responsibilities and collaborative decision-making remains a professional growth goal.

## Software Engineering, Algorithms, and Databases

My coursework taught me to consider maintainability alongside functionality. In my dashboard enhancement, I separated configuration, database access, services, layout, and callbacks into clearer components. My instructor recognized these improvements and the 19 automated tests included in that enhancement. This experience reinforced the value of modular design and error handling while also showing me that isolated tests do not replace database integration and browser testing.

Working with algorithms helped me evaluate efficiency rather than assume that a working solution was an effective one. My nearest-location enhancement combines Haversine distance calculations with a bounded heap to identify nearby records without sorting every candidate. Through correctness tests and benchmarks, I examined trade-offs involving processing time, memory use, and implementation complexity. This work strengthened my ability to distinguish an algorithm’s expected behavior from performance demonstrated under specific test conditions.

Database work strengthened my understanding of how application behavior depends on data access decisions. I implemented pagination, sorting, aggregation, indexing, and access controls. Performance evaluation taught me to distinguish improvements in individual queries from improvements in the entire application. My instructor specifically recognized this distinction and recommended exploring cursor-based pagination to address the limitations of large offsets.

These lessons transfer to network administration because meaningful troubleshooting requires identifying the actual bottleneck and measuring the effect of a change. A successful adjustment to one component does not automatically prove that the entire system has improved.

## Security and Professional Values

Security is central to how I want to approach my career. Configuring MongoDB authorization and checking access behavior reinforced that a security setting is not sufficient evidence of protection; its enforcement must be tested. I also learned that configuration errors can affect both availability and security. These experiences support my interest in access management, dependable infrastructure, and careful verification.

The portfolio process also strengthened my commitment to making claims that match the available evidence. Rather than treating an enhancement as finished simply because it works, I now place greater importance on documenting constraints, identifying future improvements, and explaining what testing does and does not establish.

For a network administrator, this approach supports responsible maintenance decisions. Changes should be deliberate, access should match operational needs, and documentation should help others understand the system and its limitations.

## Portfolio Overview and Course Outcomes

My portfolio presents the Grazioso Salvare dashboard as one connected artifact enhanced across software design and engineering, algorithms and data structures, and databases. Together, these enhancements demonstrate how maintainability, efficiency, and security contribute to a dependable system.

The written narratives and code review support Course Outcome 2 through professional communication. The nearest-location search and its evaluation support Course Outcome 3 through algorithmic problem-solving and consideration of trade-offs. The implementation, testing, and database work support Course Outcome 4 through the use of computing tools and practices to address a practical problem. Authorization, access controls, validation, and configuration decisions support Course Outcome 5 through a security mindset.

Evidence for Course Outcome 1, which concerns building collaborative environments, remains less developed. My documentation can support shared understanding, and responding to instructor feedback has helped me practice evaluating outside perspectives. However, these activities do not independently demonstrate team collaboration. Recognizing this limitation gives me a clear goal: to gain experience contributing to shared technical work, coordinating responsibilities, and participating in collaborative decisions.

This portfolio represents my progress toward becoming a network administrator who investigates problems carefully, explains decisions clearly, and maintains systems with reliability and security in mind. It also identifies areas where I need continued practice. I view that combination of demonstrated skills and honest reflection as an important foundation for professional growth.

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
