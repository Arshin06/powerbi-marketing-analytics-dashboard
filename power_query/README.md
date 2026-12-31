# Power Query reconstruction

The project's model.bim contains gzip/base64 embedded copies of the included raw CSVs. Refreshing the native project should not need a machine-specific source path. If reconstructing manually, create a text parameter `DataFolder` with the absolute path to this repository's data directory. In Power BI Desktop, create blank queries named **Campaign Daily**, **Campaigns**, **Regions** and **Calendar**, pasting each corresponding M file into Advanced Editor (Calendar does not require DataFolder). Close & Apply.

The file-based M queries match the embedded query transformations: promote CSV headers, set explicit column types, trim text keys, remove duplicate record IDs, and create a complete 181-date calendar. Apply the relationship guide, mark Calendar as a date table if necessary, and implement the three calculated columns and 18 measures from the DAX documentation.

To edit dataset values, use the file-based queries or rebuild embedded partitions by running python src/build_project.py. Extend Calendar if adding dates outside H1 2025.
