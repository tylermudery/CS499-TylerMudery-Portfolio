---
layout: default
title: Algorithms and Data Structures
---

[Home](./) | [Software Design](software-design.html) | [Algorithms](algorithms.html) | [Databases](databases.html)

# Algorithms and Data Structures

**Enhancement Two — Nearest-Recorded-Location Search**

## Artifact Description

My artifact is a Python-based animal rescue dashboard that retrieves animal records from MongoDB and presents them through an interactive web interface. Users can filter records by rescue category, review animal information in a table, view breed distributions, and display recorded locations on a map.

For the algorithms and data structures enhancement, I added a nearest-recorded-location search. Users provide:

- A reference latitude and longitude
- A search radius
- A maximum result count

The dashboard returns the closest qualifying records in nearest-first order. The search applies to all records matching the selected rescue profile rather than only the records visible on the current table page.

## Reasons for Selecting the Artifact

I selected this artifact because it offered an opportunity to apply an algorithm to a practical feature. The original dashboard supported filtering and visualization, but it did not rank records by their distance from a user-selected location.

Adding this capability required more than interface changes. I needed to calculate geographic distances, validate coordinates, select a limited number of results efficiently, and maintain consistent behavior across the table, chart, and map.

This enhancement demonstrates my ability to connect algorithm design with a usable application feature.

## Enhancement Design and Implementation

### Geographic Distance Calculation

The enhancement uses the Haversine formula to calculate geographic distance between the reference location and each record’s outcome coordinates.

Records with invalid coordinates are excluded, and only records within the requested radius are eligible for selection.

### Bounded Max-Heap Selection

I implemented a bounded max-heap to retain the nearest results.

The heap holds no more than the requested number of records. Once it is full, a closer candidate replaces the farthest retained record. After all candidates have been examined, the retained results are sorted into nearest-first order for display.

### Full-Sorting Comparison

I also implemented a full-sorting method as a comparison baseline. That method collects all eligible results, sorts them by distance, and selects the requested number.

Comparing the two approaches allowed me to verify correctness and measure the trade-offs between execution time and memory use.

### Complexity and Storage

For \(n\) candidates and a result limit of \(k\), the heap approach has worst-case time complexity of:

\[
O\left(n\log(k+1)+k\log(k+1)\right)
\]

Its additional selection storage is:

\[
O(k)
\]

Full sorting has worst-case time complexity of:

\[
O(n\log n)
\]

Its additional storage is:

\[
O(n)
\]

Both approaches still examine every candidate and calculate distances for valid coordinates.

### Consistent Ordering and Input Validation

The implementation uses MongoDB document identifiers to resolve equal-distance ties consistently. These identifiers are removed before records are displayed.

Search inputs are validated before database retrieval, and the result limit is restricted to whole numbers from 1 to 500.

## Testing and Performance Results

### Automated and Manual Testing

All **46 automated tests passed** in the **Python 3.13** environment.

Manual browser checks also passed for:

- Nearest searching
- Changing the result limit
- Selecting a different row
- Handling invalid input
- Clearing the search
- Changing rescue profiles

During browser testing, a search centered near Austin returned 10 records within a 100-kilometer radius. The table displayed distances in increasing order, the chart summarized the returned records, and the map displayed the selected record’s location.

### Benchmark Method

I created a repeatable benchmark using synthetic datasets containing:

- 1,000 records
- 10,000 records
- 100,000 records

Each dataset was tested with result limits of 10, 100, and 500.

The benchmark checked that the heap and sorting methods returned identical records in the same order with matching distances. It measured median execution time across five runs per method and measured peak traced Python memory separately.

### Selected Benchmark Results

For **100,000 candidates** and a limit of **10 results**:

| Measurement | Bounded Heap | Full Sorting |
|---|---:|---:|
| Median execution time | 133.498 milliseconds | 219.755 milliseconds |
| Peak traced Python memory | Approximately 21.0 KiB | Approximately 49,604.0 KiB |

In this test, the heap took approximately **39% less time**.

These measurements demonstrate the benefits of bounded selection for this workload, particularly its lower memory requirements.

### Benchmark Limitations

The results do not establish that the heap will always be faster.

The benchmark excludes:

- MongoDB retrieval
- Browser rendering
- Input dataset creation
- Display-record conversion

The memory measurements represent traced Python allocations during the search, not total application memory.

## Course Outcome Alignment

### Algorithmic Principles and Evaluation

This enhancement supports the course outcome focused on designing and evaluating computing solutions using algorithmic principles and computer science practices.

I compared two correct approaches, evaluated their complexity, and collected performance measurements to explain their trade-offs.

### Implementation Techniques and Tools

It also supports the outcome related to using well-founded techniques and tools to implement computing solutions.

I integrated the algorithm with database retrieval and dashboard behavior, added input validation, and used automated testing, manual testing, and repeatable benchmarking to evaluate the implementation.

### Security-Conscious Development

The enhancement contributes to a security-conscious approach through validation of user-provided search settings and careful handling of internal document identifiers.

These measures improve robustness and limit unnecessary exposure of implementation details, although they do not replace broader application security controls.

## Reflection and Lessons Learned

A key lesson from this enhancement was that theoretical efficiency and measured performance should be evaluated together.

A bounded heap reduces the number of retained candidates, but both methods still perform distance calculations for every valid candidate. Python’s built-in sorting is also efficient, so I needed benchmark evidence rather than assuming the heap would always be faster.

Another challenge was ensuring that the search examined the full set of matching records rather than only the displayed table page. Separating the search logic from presentation behavior helped me test the algorithm independently while keeping the table, chart, and map consistent.

I also learned the importance of describing location data accurately. The dashboard uses recorded outcome coordinates, which do not necessarily represent an animal’s current location.

The interface therefore explains that the calculated distances do not indicate:

- Driving distance
- Animal availability
- Rescue suitability

Overall, this enhancement strengthened my skills in algorithm selection, data structure implementation, validation, testing, and performance analysis. It transformed an algorithmic improvement into a working dashboard feature and provided measurable evidence for the design decisions.

## Documents and Source Code

- [Download the algorithms narrative](documents/algorithms-narrative.docx)
- [View original source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/original)
- [View enhanced source code](https://github.com/tylermudery/CS499-TylerMudery-Portfolio/tree/main/enhanced)
- [View the repository](https://github.com/tylermudery/CS499-TylerMudery-Portfolio)

---

[Previous: Software Design and Engineering](software-design.html) | [Return to Home](./) | [Next: Databases](databases.html)
