from __future__ import annotations


ANALYSIS_QUERIES = [
    {
        "id": 1,
        "title": "City supply and receiver coverage gap",
        "category": "Network Planning",
        "priority": "High",
        "owner": "Regional Operations",
        "problem": "Which cities have receivers but insufficient local provider coverage?",
        "decision": "Prioritize provider recruitment and cross-city pickup partnerships.",
        "kpi": "Provider-to-receiver coverage gap by city",
        "solution": (
            "Recruit providers in receiver-heavy cities and create scheduled pickup routes "
            "from nearby provider-heavy cities."
        ),
        "sql": """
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
""",
    },
    {
        "id": 2,
        "title": "Provider segment contribution performance",
        "category": "Partner Management",
        "priority": "Medium",
        "owner": "Provider Partnerships",
        "problem": "Which provider segment contributes the most usable food supply?",
        "decision": "Allocate partnership effort toward the most productive provider types.",
        "kpi": "Total donated quantity and average quantity per listing",
        "solution": (
            "Create segment-specific onboarding and recognition programs, while helping "
            "lower-volume segments increase donation frequency."
        ),
        "sql": """
SELECT Provider_Type, COUNT(*) AS Listing_Count, SUM(Quantity) AS Total_Quantity,
       ROUND(AVG(Quantity), 2) AS Average_Quantity
FROM food_listings
GROUP BY Provider_Type
ORDER BY Total_Quantity DESC;
""",
    },
    {
        "id": 3,
        "title": "Provider contact activation by city",
        "category": "Dispatch Operations",
        "priority": "Medium",
        "owner": "Local Coordinator",
        "problem": "How can coordinators immediately contact providers in a selected city?",
        "decision": "Build a city-specific outreach and pickup contact list.",
        "kpi": "Contactable providers in selected city",
        "solution": (
            "Use the live contact directory for pickup coordination, provider activation, "
            "and emergency redistribution calls."
        ),
        "parameter": "city",
        "sql": """
SELECT Provider_ID, Name, Type, Address, City, Contact
FROM providers
WHERE City = :city
ORDER BY Name;
""",
    },
    {
        "id": 4,
        "title": "Receiver engagement and completion",
        "category": "Receiver Success",
        "priority": "Medium",
        "owner": "Receiver Partnerships",
        "problem": "Which receivers are highly engaged, and are their claims being completed?",
        "decision": "Identify reliable receivers and receivers needing process support.",
        "kpi": "Claims and completion rate per receiver",
        "solution": (
            "Create preferred-receiver status for reliable organizations and provide "
            "pickup support to high-demand receivers with low completion rates."
        ),
        "sql": """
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
""",
    },
    {
        "id": 5,
        "title": "Real-time claimable inventory",
        "category": "Inventory Control",
        "priority": "Critical",
        "owner": "Marketplace Operations",
        "problem": "How much food is genuinely claimable right now?",
        "decision": "Determine whether the marketplace has inventory available for receivers.",
        "kpi": "Unexpired listings without a completed claim",
        "solution": (
            "Only show unexpired, non-completed listings as claimable and send alerts when "
            "live inventory falls below an operating threshold."
        ),
        "sql": """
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
""",
    },
    {
        "id": 6,
        "title": "City marketplace activity",
        "category": "Network Planning",
        "priority": "Medium",
        "owner": "Regional Operations",
        "problem": "Which cities generate the most listings and completed distributions?",
        "decision": "Select cities for operational hubs and local campaigns.",
        "kpi": "Listings, claims, and completed claims by city",
        "solution": (
            "Build operating hubs in high-volume cities and launch demand-generation "
            "campaigns in cities with supply but weak claim completion."
        ),
        "sql": """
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
""",
    },
    {
        "id": 7,
        "title": "Food-type supply and demand match",
        "category": "Demand Planning",
        "priority": "High",
        "owner": "Marketplace Operations",
        "problem": "Does the available food-type mix match receiver demand?",
        "decision": "Adjust provider sourcing toward food types with high demand.",
        "kpi": "Claims per listing and completion rate by food type",
        "solution": (
            "Recruit supply for high-demand food types and improve receiver awareness for "
            "food types with high supply but weaker demand."
        ),
        "sql": """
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
""",
    },
    {
        "id": 8,
        "title": "Food-item demand ranking",
        "category": "Demand Planning",
        "priority": "Medium",
        "owner": "Provider Partnerships",
        "problem": "Which food items attract the most receiver demand?",
        "decision": "Guide providers on the food items most likely to be redistributed.",
        "kpi": "Claims per food-item listing",
        "solution": (
            "Share demand rankings with providers and prioritize collection capacity for "
            "frequently requested food categories."
        ),
        "sql": """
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
""",
    },
    {
        "id": 9,
        "title": "Provider fulfillment reliability",
        "category": "Partner Management",
        "priority": "High",
        "owner": "Provider Partnerships",
        "problem": "Which providers reliably convert claims into completed distributions?",
        "decision": "Recognize reliable partners and intervene with underperforming partners.",
        "kpi": "Completed claims and provider completion rate",
        "solution": (
            "Create provider scorecards, preferred-partner recognition, and corrective "
            "support for partners with repeated cancellations."
        ),
        "sql": """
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
""",
    },
    {
        "id": 10,
        "title": "Claim conversion funnel",
        "category": "Marketplace Operations",
        "priority": "Critical",
        "owner": "Marketplace Operations",
        "problem": "What proportion of claims completes, remains pending, or gets cancelled?",
        "decision": "Identify the largest source of claim-process loss.",
        "kpi": "Completed, pending, and cancelled claim percentages",
        "solution": (
            "Set status service-level agreements, automate reminders, and require "
            "cancellation reasons to improve claim conversion."
        ),
        "sql": """
SELECT Status, COUNT(*) AS Claim_Count,
       ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM claims), 2) AS Percentage
FROM claims
GROUP BY Status
ORDER BY Claim_Count DESC;
""",
    },
    {
        "id": 11,
        "title": "Distribution reach across receivers",
        "category": "Social Impact",
        "priority": "Medium",
        "owner": "Impact Measurement",
        "problem": "How widely is completed food distribution reaching the receiver network?",
        "decision": "Measure whether impact is broad or concentrated among a small group.",
        "kpi": "Active receivers and referenced completed quantity",
        "solution": (
            "Track claimed quantity in future transactions and expand outreach to registered "
            "receivers with no completed claims."
        ),
        "note": (
            "The source data has no Claim_Quantity. Referenced quantity uses the full food "
            "listing quantity and can overstate actual distribution."
        ),
        "sql": """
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
""",
    },
    {
        "id": 12,
        "title": "Meal-type demand and conversion",
        "category": "Demand Planning",
        "priority": "Medium",
        "owner": "Marketplace Operations",
        "problem": "Which meal types receive demand, and which convert successfully?",
        "decision": "Plan collection schedules and receiver notifications by meal type.",
        "kpi": "Claims and completion rate by meal type",
        "solution": (
            "Schedule pickups and alerts around the most demanded meal types while "
            "investigating low-conversion meal categories."
        ),
        "sql": """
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
""",
    },
    {
        "id": 13,
        "title": "Provider donation volume and utilization",
        "category": "Partner Management",
        "priority": "High",
        "owner": "Provider Partnerships",
        "problem": "Do high-volume providers also generate successful distributions?",
        "decision": "Avoid measuring partner value only by donated quantity.",
        "kpi": "Donated quantity, claims, and completed claims per provider",
        "solution": (
            "Use a balanced provider scorecard combining volume with completed distribution "
            "and target promotion where high-volume donations remain unclaimed."
        ),
        "sql": """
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
""",
    },
    {
        "id": 14,
        "title": "Unclaimed inventory waste risk",
        "category": "Waste Prevention",
        "priority": "Critical",
        "owner": "Dispatch Operations",
        "problem": "Which listings received no receiver interest and risk becoming waste?",
        "decision": "Trigger redistribution before unclaimed food expires.",
        "kpi": "Unclaimed listings and unclaimed quantity",
        "solution": (
            "Send escalating alerts, broaden the receiver radius, and bundle low-interest "
            "items into coordinated pickups."
        ),
        "sql": """
SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location,
       f.Food_Type, f.Meal_Type, p.Name AS Provider_Name, p.Contact
FROM food_listings f
JOIN providers p ON p.Provider_ID = f.Provider_ID
LEFT JOIN claims c ON c.Food_ID = f.Food_ID
WHERE c.Claim_ID IS NULL
ORDER BY date(f.Expiry_Date), f.Quantity DESC
""",
    },
    {
        "id": 15,
        "title": "Post-expiry claim compliance",
        "category": "Food Safety",
        "priority": "Critical",
        "owner": "Compliance",
        "problem": "Are claims being submitted after the food expiry date?",
        "decision": "Prevent unsafe or invalid food-claim transactions.",
        "kpi": "Claims submitted after expiry",
        "solution": (
            "Block expired listings automatically, remove them from search, and alert "
            "compliance when any post-expiry claim is detected."
        ),
        "sql": """
SELECT c.Claim_ID, c.Status, c.Timestamp, f.Food_ID, f.Food_Name, f.Expiry_Date,
       f.Location, r.Name AS Receiver_Name
FROM claims c
JOIN food_listings f ON f.Food_ID = c.Food_ID
JOIN receivers r ON r.Receiver_ID = c.Receiver_ID
WHERE datetime(c.Timestamp) > datetime(f.Expiry_Date, '+1 day')
ORDER BY datetime(c.Timestamp) DESC;
""",
    },
    {
        "id": 16,
        "title": "Pending-claim aging and SLA breach",
        "category": "Marketplace Operations",
        "priority": "Critical",
        "owner": "Marketplace Operations",
        "problem": "Which pending claims have remained unresolved beyond the service SLA?",
        "decision": "Escalate stale pending claims before food becomes unusable.",
        "kpi": "Pending claims older than 24 hours",
        "solution": (
            "Introduce 2-hour reminders, 24-hour escalation, and automatic release of "
            "inventory when a receiver does not confirm."
        ),
        "sql": """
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
""",
    },
    {
        "id": 17,
        "title": "Cancellation risk by provider segment",
        "category": "Partner Management",
        "priority": "High",
        "owner": "Provider Partnerships",
        "problem": "Which provider types experience the highest claim cancellation rate?",
        "decision": "Target process improvements at the highest-risk partner segments.",
        "kpi": "Cancellation rate by provider type",
        "solution": (
            "Analyze cancellation reasons by provider segment, improve listing accuracy, "
            "and confirm pickup readiness before publishing."
        ),
        "sql": """
SELECT f.Provider_Type,
       COUNT(c.Claim_ID) AS Total_Claims,
       SUM(CASE WHEN c.Status = 'Cancelled' THEN 1 ELSE 0 END) AS Cancelled_Claims,
       ROUND(SUM(CASE WHEN c.Status = 'Cancelled' THEN 1 ELSE 0 END) * 100.0
             / COUNT(c.Claim_ID), 2) AS Cancellation_Rate
FROM claims c
JOIN food_listings f ON f.Food_ID = c.Food_ID
GROUP BY f.Provider_Type
ORDER BY Cancellation_Rate DESC;
""",
    },
    {
        "id": 18,
        "title": "Claim timing versus expiry window",
        "category": "Waste Prevention",
        "priority": "High",
        "owner": "Dispatch Operations",
        "problem": "How much time remains before expiry when receivers submit claims?",
        "decision": "Set urgency rules based on remaining shelf life.",
        "kpi": "Claims by days remaining before expiry",
        "solution": (
            "Use urgency badges and faster notifications for listings with two days or less "
            "remaining before expiry."
        ),
        "sql": """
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
""",
    },
    {
        "id": 19,
        "title": "City supply-to-demand utilization",
        "category": "Network Planning",
        "priority": "High",
        "owner": "Regional Operations",
        "problem": "Which cities have strong food supply but weak receiver claim activity?",
        "decision": "Target local receiver outreach and redistribution routes.",
        "kpi": "Claims per listing by city",
        "solution": (
            "Promote listings to nearby receivers and create cross-city distribution routes "
            "for locations with weak claims per listing."
        ),
        "sql": """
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
""",
    },
    {
        "id": 20,
        "title": "Receiver-segment success rate",
        "category": "Receiver Success",
        "priority": "High",
        "owner": "Receiver Partnerships",
        "problem": "Which receiver types successfully complete claims, and which need support?",
        "decision": "Design differentiated engagement for NGOs, charities, shelters, and individuals.",
        "kpi": "Claim completion and cancellation rate by receiver type",
        "solution": (
            "Offer segment-specific onboarding, pickup support, and communication channels "
            "to improve completion for lower-performing receiver groups."
        ),
        "sql": """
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
""",
    },
    {
        "id": 21,
        "title": "Oversubscription and duplicate completion risk",
        "category": "Inventory Control",
        "priority": "Critical",
        "owner": "Product and Data",
        "problem": "Are multiple claims being completed against the same food listing?",
        "decision": "Protect inventory integrity and prevent double allocation.",
        "kpi": "Listings with multiple completed claims",
        "solution": (
            "Add transaction-level Claim_Quantity and Remaining_Quantity fields, lock inventory "
            "during confirmation, and prevent completion beyond available quantity."
        ),
        "sql": """
SELECT f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location,
       COUNT(c.Claim_ID) AS Completed_Claims,
       GROUP_CONCAT(c.Receiver_ID) AS Receiver_IDs
FROM food_listings f
JOIN claims c ON c.Food_ID = f.Food_ID AND c.Status = 'Completed'
GROUP BY f.Food_ID, f.Food_Name, f.Quantity, f.Expiry_Date, f.Location
HAVING COUNT(c.Claim_ID) > 1
ORDER BY Completed_Claims DESC, f.Food_ID;
""",
    },
]
