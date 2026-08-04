USE UK_Property_Prices;
GO

-- =====================================================================
-- OPTIMIZATION 1: Add Computed Columns (Persisted)
-- =====================================================================
-- Instead of calculating YEAR(Date) and MONTH(Date) in every query,
-- we add persisted computed columns. This is calculated once and stored.
ALTER TABLE dbo.Property_Sales
ADD 
    [Year] AS YEAR([Date]) PERSISTED,
    [Month] AS MONTH([Date]) PERSISTED,
    [MonthYear] AS CAST(CAST(YEAR([Date]) AS VARCHAR(4)) + '-' + 
                        RIGHT('0' + CAST(MONTH([Date]) AS VARCHAR(2)), 2) AS VARCHAR(7)) PERSISTED;
GO

-- =====================================================================
-- OPTIMIZATION 2: Create Clustered Index (CRITICAL)
-- =====================================================================
-- This physically reorganizes the data on disk by Date.
-- Most queries filter by date range, so this is the best choice.
CREATE CLUSTERED INDEX IX_Property_Sales_Date 
ON dbo.Property_Sales ([Date]);
GO

-- =====================================================================
-- OPTIMIZATION 3: Create Non-Clustered Indexes for Common Filters
-- =====================================================================
-- Geographic queries (by County/District)
CREATE NONCLUSTERED INDEX IX_Property_Sales_County 
ON dbo.Property_Sales ([County], [Date])
INCLUDE ([Price], [PropertyType]);
GO

-- Property Type queries
CREATE NONCLUSTERED INDEX IX_Property_Sales_PropertyType 
ON dbo.Property_Sales ([PropertyType], [Date])
INCLUDE ([Price], [County]);
GO

-- Town/City queries
CREATE NONCLUSTERED INDEX IX_Property_Sales_TownCity 
ON dbo.Property_Sales ([TownCity], [Date])
INCLUDE ([Price]);
GO

-- =====================================================================
-- OPTIMIZATION 4: Create Columnstore Index (Enterprise-Level)
-- =====================================================================
-- For analytical workloads with 28M+ rows, Columnstore provides:
-- - 10x compression (saves disk space)
-- - 10-100x faster aggregation queries
-- This is the gold standard for data warehousing
CREATE COLUMNSTORE INDEX CSI_Property_Sales_Analytics
ON dbo.Property_Sales (
    [Date], [Year], [Month], [Price], 
    [County], [District], [TownCity],
    [PropertyType], [Duration], [OldNew]
);
GO

-- =====================================================================
-- OPTIMIZATION 5: Update Statistics
-- =====================================================================
-- Tells SQL Server about data distribution for better query plans
UPDATE STATISTICS dbo.Property_Sales WITH FULLSCAN;
GO