-- Local Food Wastage Management System
-- 21 real-life, business-oriented SQL problem statements
-- Generated from queries.py

-- 1. City supply and receiver coverage gap
-- Business problem: Which cities have receivers but insufficient local provider coverage?
WITH cities AS (
    SELECT City FROM providers
    UNION
    SELECT City FROM receivers
),
provider_counts AS (
    SELECT City, COUNT(*) AS Provider_Count FROM providers GROUP BY City
),
receiver_counts AS (
    SELECT City, COUNT(*) AS Receiver_Count FROM receivers GROUP BY City
)
SELECT c.City,
       COALESCE(p.Provider_Count, 0) AS Provider_Count,
       COALESCE(r.Receiver_Count, 0) AS Receiver_Count,
       COALESCE(p.Provider_Count, 0) - COALESCE(r.Receiver_Count, 0) AS Coverage_Gap
FROM cities c
LEFT JOIN provider_counts p ON p.City = c.City
LEFT JOIN receiver_counts r ON r.City = c.City
ORDER BY Coverage_Gap ASC, Receiver_Count DESC, c.City;

-- 2. Provider segment contribution performance
-- Business problem: Which provider segment contributes the most usable food supply?
SELECT Provider_Type, COUNT(*) AS Listing_Count, SUM(Quantity) AS Total_Quantity,
       ROUND(AVG(Quantity), 2) AS Average_Quantity
FROM food_listings
GROUP BY Provider_Type
ORDER BY Total_Quantity DESC;

-- 3. Provider contact activation by city
-- Business problem: How can coordinators immediately contact providers in a selected city?
SELECT Provider_ID, Name, Type, Address, City, Contact
FROM providers
WHERE City = :city
ORDER BY Name;

-- 4. Receiver engagement and completion
-- Business problem: Which receivers are highly engaged, and are their claims being completed?
SELECT r.Receiver_ID, r.Name, r.Type, r.City,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims,
       ROUND(SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) * 100.0
             / COUNT(c.Claim_ID), 2) AS Completion_Rate
FROM receivers r
JOIN claims c ON c.Receiver_ID = r.Receiver_ID
GROUP BY r.Receiver_ID, r.Name, r.Type, r.City
ORDER BY Total_Claims DESC, Completion_Rate DESC, r.Receiver_ID
LIMIT 25;

-- 5. Real-time claimable inventory
-- Business problem: How much food is genuinely claimable right now?
SELECT
    COUNT(*) AS Total_Listings,
    SUM(Quantity) AS Total_Listed_Quantity,
    SUM(CASE WHEN date(Expiry_Date) >= date('now') THEN 1 ELSE 0 END)
        AS Unexpired_Listings,
    SUM(CASE WHEN date(Expiry_Date) >= date('now')
              AND NOT EXISTS (
                  SELECT 1 FROM claims c
                  WHERE c.Food_ID = food_listings.Food_ID AND c.Status = 'Completed'
              )
             THEN 1 ELSE 0 END) AS Claimable_Listings,
    SUM(CASE WHEN date(Expiry_Date) >= date('now')
              AND NOT EXISTS (
                  SELECT 1 FROM claims c
                  WHERE c.Food_ID = food_listings.Food_ID AND c.Status = 'Completed'
              )
             THEN Quantity ELSE 0 END) AS Claimable_Quantity
FROM food_listings;

-- 6. City marketplace activity
-- Business problem: Which cities generate the most listings and completed distributions?
SELECT f.Location AS City,
       COUNT(DISTINCT f.Food_ID) AS Listing_Count,
       SUM(f.Quantity) AS Listed_Quantity,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
FROM food_listings f
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Location
ORDER BY Listing_Count DESC, Completed_Claims DESC, City
LIMIT 25;

-- 7. Food-type supply and demand match
-- Business problem: Does the available food-type mix match receiver demand?
SELECT f.Food_Type,
       COUNT(DISTINCT f.Food_ID) AS Listing_Count,
       SUM(f.Quantity) AS Listed_Quantity,
       COUNT(c.Claim_ID) AS Total_Claims,
       ROUND(COUNT(c.Claim_ID) * 1.0 / COUNT(DISTINCT f.Food_ID), 2)
           AS Claims_Per_Listing,
       ROUND(SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) * 100.0
             / NULLIF(COUNT(c.Claim_ID), 0), 2) AS Claim_Completion_Rate
FROM food_listings f
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Food_Type
ORDER BY Claims_Per_Listing DESC;

-- 8. Food-item demand ranking
-- Business problem: Which food items attract the most receiver demand?
SELECT f.Food_Name,
       COUNT(DISTINCT f.Food_ID) AS Listing_Count,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims,
       ROUND(COUNT(c.Claim_ID) * 1.0 / COUNT(DISTINCT f.Food_ID), 2)
           AS Claims_Per_Listing
FROM food_listings f
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Food_Name
ORDER BY Claims_Per_Listing DESC, Total_Claims DESC;

-- 9. Provider fulfillment reliability
-- Business problem: Which providers reliably convert claims into completed distributions?
SELECT p.Provider_ID, p.Name, p.Type,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims,
       SUM(CASE WHEN c.Status = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled_Claims,
       ROUND(SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) * 100.0
             / COUNT(c.Claim_ID), 2) AS Completion_Rate
FROM providers p
JOIN food_listings f ON f.Provider_ID = p.Provider_ID
JOIN claims c ON c.Food_ID = f.Food_ID
GROUP BY p.Provider_ID, p.Name, p.Type
ORDER BY Completed_Claims DESC, Completion_Rate DESC
LIMIT 25;

-- 10. Claim conversion funnel
-- Business problem: What proportion of claims completes, remains pending, or gets cancelled?
SELECT Status, COUNT(*) AS Claim_Count,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) AS Percentage
FROM claims
GROUP BY Status
ORDER BY Claim_Count DESC;

-- 11. Distribution reach across receivers
-- Business problem: How widely is completed food distribution reaching the receiver network?
SELECT
    COUNT(DISTINCT r.Receiver_ID) AS Registered_Receivers,
    COUNT(DISTINCT CASE WHEN c.Status = 'Completed' THEN r.Receiver_ID END)
        AS Receivers_With_Completed_Claims,
    ROUND(COUNT(DISTINCT CASE WHEN c.Status = 'Completed' THEN r.Receiver_ID END)
          * 100.0 / COUNT(DISTINCT r.Receiver_ID), 2) AS Receiver_Reach_Rate,
    COALESCE(SUM(CASE WHEN c.Status = 'Completed' THEN f.Quantity ELSE 0 END), 0)
        AS Referenced_Completed_Quantity
FROM receivers r
LEFT JOIN claims c ON c.Receiver_ID = r.Receiver_ID
LEFT JOIN food_listings f ON f.Food_ID = c.Food_ID;

-- 12. Meal-type demand and conversion
-- Business problem: Which meal types receive demand, and which convert successfully?
SELECT f.Meal_Type,
       COUNT(DISTINCT f.Food_ID) AS Listing_Count,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims,
       ROUND(SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) * 100.0
             / NULLIF(COUNT(c.Claim_ID), 0), 2) AS Completion_Rate
FROM food_listings f
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Meal_Type
ORDER BY Total_Claims DESC;

-- 13. Provider donation volume and utilization
-- Business problem: Do high-volume providers also generate successful distributions?
SELECT p.Provider_ID, p.Name, p.Type,
       COUNT(DISTINCT f.Food_ID) AS Listing_Count,
       COALESCE(MAX(pv.Donated_Quantity), 0) AS Donated_Quantity,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
FROM providers p
LEFT JOIN food_listings f ON f.Provider_ID = p.Provider_ID
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
LEFT JOIN (
    SELECT Provider_ID, SUM(Quantity) AS Donated_Quantity
    FROM food_listings
    GROUP BY Provider_ID
) pv ON pv.Provider_ID = p.Provider_ID
GROUP BY p.Provider_ID, p.Name, p.Type
ORDER BY Donated_Quantity DESC, Completed_Claims DESC
LIMIT 25;

-- 14. Unclaimed inventory waste risk
-- Business problem: Which listings received no receiver interest and risk becoming waste?
SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location,
       f.Food_Type, f.Meal_Type, p.Name AS Provider_Name, p.Contact
FROM food_listings f
JOIN providers p ON p.Provider_ID = f.Provider_ID
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
WHERE c.Claim_ID IS NULL
ORDER BY date(f.Expiry_Date), f.Quantity DESC

-- 15. Post-expiry claim compliance
-- Business problem: Are claims being submitted after the food expiry date?
SELECT c.Claim_ID, c.Status, c.Timestamp, f.Food_ID, f.Food_Name, f.Expiry_Date,
       f.Location, r.Name AS Receiver_Name
FROM claims c
JOIN food_listings f ON f.Food_ID = c.Food_ID
JOIN receivers r ON r.Receiver_ID = c.Receiver_ID
WHERE datetime(c.Timestamp) > datetime(f.Expiry_Date, '+1 day')
ORDER BY datetime(c.Timestamp) DESC;

-- 16. Pending-claim aging and SLA breach
-- Business problem: Which pending claims have remained unresolved beyond the service SLA?
SELECT c.Claim_ID, c.Timestamp, f.Food_ID, f.Food_Name, f.Expiry_Date,
       p.Name AS Provider_Name, p.Contact AS Provider_Contact,
       r.Name AS Receiver_Name, r.Contact AS Receiver_Contact,
       CAST(julianday('now') - julianday(c.Timestamp) AS INTEGER) AS Pending_Age_Days
FROM claims c
JOIN food_listings f ON f.Food_ID = c.Food_ID
JOIN providers p ON p.Provider_ID = f.Provider_ID
JOIN receivers r ON r.Receiver_ID = c.Receiver_ID
WHERE c.Status = 'Pending'
ORDER BY Pending_Age_Days DESC, c.Claim_ID;

-- 17. Cancellation risk by provider segment
-- Business problem: Which provider types experience the highest claim cancellation rate?
SELECT f.Provider_Type,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled_Claims,
       ROUND(SUM(CASE WHEN c.Status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0
             / COUNT(c.Claim_ID), 2) AS Cancellation_Rate
FROM claims c
JOIN food_listings f ON f.Food_ID = c.Food_ID
GROUP BY f.Provider_Type
ORDER BY Cancellation_Rate DESC;

-- 18. Claim timing versus expiry window
-- Business problem: How much time remains before expiry when receivers submit claims?
SELECT
    CASE
        WHEN julianday(f.Expiry_Date) - julianday(date(c.Timestamp)) < 0
            THEN 'After expiry'
        WHEN julianday(f.Expiry_Date) - julianday(date(c.Timestamp)) <= 2
            THEN '0-2 days'
        WHEN julianday(f.Expiry_Date) - julianday(date(c.Timestamp)) <= 5
            THEN '3-5 days'
        ELSE '6+ days'
    END AS Expiry_Window,
    COUNT(*) AS Total_Claims,
    SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims,
    ROUND(SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2) AS Completion_Rate
FROM claims c
JOIN food_listings f ON f.Food_ID = c.Food_ID
GROUP BY Expiry_Window
ORDER BY CASE Expiry_Window
    WHEN 'After expiry' THEN 1 WHEN '0-2 days' THEN 2
    WHEN '3-5 days' THEN 3 ELSE 4 END;

-- 19. City supply-to-demand utilization
-- Business problem: Which cities have strong food supply but weak receiver claim activity?
SELECT f.Location AS City,
       COUNT(DISTINCT f.Food_ID) AS Listing_Count,
       SUM(f.Quantity) AS Listed_Quantity,
       COUNT(c.Claim_ID) AS Total_Claims,
       ROUND(COUNT(c.Claim_ID) * 1.0 / COUNT(DISTINCT f.Food_ID), 2)
           AS Claims_Per_Listing,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims
FROM food_listings f
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
GROUP BY f.Location
HAVING COUNT(DISTINCT f.Food_ID) >= 2
ORDER BY Claims_Per_Listing ASC, Listing_Count DESC, City
LIMIT 50;

-- 20. Receiver-segment success rate
-- Business problem: Which receiver types successfully complete claims, and which need support?
SELECT r.Type AS Receiver_Type,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) AS Completed_Claims,
       SUM(CASE WHEN c.Status = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled_Claims,
       ROUND(SUM(CASE WHEN c.Status = 'Completed' THEN 1 ELSE 0 END) * 100.0
             / COUNT(c.Claim_ID), 2) AS Completion_Rate
FROM claims c
JOIN receivers r ON r.Receiver_ID = c.Receiver_ID
GROUP BY r.Type
ORDER BY Completion_Rate DESC;

-- 21. Oversubscription and duplicate completion risk
-- Business problem: Are multiple claims being completed against the same food listing?
SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location,
       COUNT(c.Claim_ID) AS Completed_Claims,
       GROUP_CONCAT(c.Receiver_ID) AS Receiver_IDs
FROM food_listings f
JOIN claims c ON c.Food_ID = f.Food_ID AND c.Status = 'Completed'
GROUP BY f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location
HAVING COUNT(c.Claim_ID) > 1
ORDER BY Completed_Claims DESC, f.Food_ID;
