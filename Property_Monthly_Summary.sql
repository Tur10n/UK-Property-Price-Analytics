USE uk_property_prices;
go
CREATE or ALTER VIEW dbo.vw_property_monthly_summary AS
SELECT -- Time Dimensions
         Year([date])            AS [Year],
         Month([date])           AS [Month],
         Datename(month, [date]) AS [MonthName],
         -- Geographic Dimensions
         [county],
         [district],
         [towncity],
         -- Property Dimensions
         -- D=Detached, S=Semi-Detached, T=Terraced, F=Flats
         CASE
                  WHEN [propertytype] = 'D' THEN 'Detached'
                  WHEN [propertytype] = 'S' THEN 'Semi-Detached'
                  WHEN [propertytype] = 'T' THEN 'Terraced'
                  WHEN [propertytype] = 'F' THEN 'Flats'
         END AS [PropertyType],
         -- F=Freehold, L=Leasehold
         CASE
                  WHEN [duration] = 'F' THEN 'Freehold'
                  WHEN [duration] = 'L' THEN 'Leasehold'
         END AS [Duration],
         CASE
                  WHEN [oldnew] = 'Y' THEN 'New build'
                  WHEN [oldnew] = 'N' THEN 'Established'
         END AS [OldNew],
         -- Y=New build, N=Established
         -- Aggregated Metrics
         Count(transactionid) AS [TotalTransactions],
         Sum(price)           AS [TotalRevenue],
         Avg(price)           AS [AveragePrice],
         Min(price)           AS [MinPrice],
         Max(price)           AS [MaxPrice]
FROM     dbo.property_sales
WHERE    [date] >= '2013-01-01' -- Optional: Filter to recent years for faster initial dashboard loading
GROUP BY Year([date]),
         Month([date]),
         Datename(month, [date]),
         [county],
         [district],
         [towncity],
         [propertytype],
         [duration],
         [oldnew];
 go
