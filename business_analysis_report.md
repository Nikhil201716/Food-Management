# Business Analysis Report

## Local Food Wastage Management System

Generated from the current SQLite database on 2026-06-12 10:56.

This report converts 21 real-life operational problems into live findings, business insights, decisions, solutions, owners, and measurable KPIs.

> Dataset context: the original records describe March 2025 activity. Real-time findings use the current database state and today's date; CRUD changes are reflected the next time this report is generated.

## 1. City supply and receiver coverage gap

**Category:** Network Planning  
**Priority:** High  
**Decision owner:** Regional Operations  
**Problem statement:** Which cities have receivers but insufficient local provider coverage?  
**Live finding:** 915 cities have receivers but no local provider. New Christopher has a coverage gap of -3.  
**Business insight:** Prioritize provider recruitment and cross-city pickup partnerships.  
**Recommended solution:** Recruit providers in receiver-heavy cities and create scheduled pickup routes from nearby provider-heavy cities.  
**Success KPI:** Provider-to-receiver coverage gap by city  

## 2. Provider segment contribution performance

**Category:** Partner Management  
**Priority:** Medium  
**Decision owner:** Provider Partnerships  
**Problem statement:** Which provider segment contributes the most usable food supply?  
**Live finding:** Restaurant contributes the most listed quantity (6,923 units across 258 listings).  
**Business insight:** Allocate partnership effort toward the most productive provider types.  
**Recommended solution:** Create segment-specific onboarding and recognition programs, while helping lower-volume segments increase donation frequency.  
**Success KPI:** Total donated quantity and average quantity per listing  

## 3. Provider contact activation by city

**Category:** Dispatch Operations  
**Priority:** Medium  
**Decision owner:** Local Coordinator  
**Problem statement:** How can coordinators immediately contact providers in a selected city?  
**Live finding:** The selected city has 3 contactable food providers.  
**Business insight:** Build a city-specific outreach and pickup contact list.  
**Recommended solution:** Use the live contact directory for pickup coordination, provider activation, and emergency redistribution calls.  
**Success KPI:** Contactable providers in selected city  

## 4. Receiver engagement and completion

**Category:** Receiver Success  
**Priority:** Medium  
**Decision owner:** Receiver Partnerships  
**Problem statement:** Which receivers are highly engaged, and are their claims being completed?  
**Live finding:** Matthew Webb has the highest claim activity with 5 claims and a 40.0% completion rate.  
**Business insight:** Identify reliable receivers and receivers needing process support.  
**Recommended solution:** Create preferred-receiver status for reliable organizations and provide pickup support to high-demand receivers with low completion rates.  
**Success KPI:** Claims and completion rate per receiver  

## 5. Real-time claimable inventory

**Category:** Inventory Control  
**Priority:** Critical  
**Decision owner:** Marketplace Operations  
**Problem statement:** How much food is genuinely claimable right now?  
**Live finding:** Only 0 listings and 0 units are claimable right now.  
**Business insight:** Determine whether the marketplace has inventory available for receivers.  
**Recommended solution:** Only show unexpired, non-completed listings as claimable and send alerts when live inventory falls below an operating threshold.  
**Success KPI:** Unexpired listings without a completed claim  

## 6. City marketplace activity

**Category:** Network Planning  
**Priority:** Medium  
**Decision owner:** Regional Operations  
**Problem statement:** Which cities generate the most listings and completed distributions?  
**Live finding:** South Kathryn leads marketplace supply with 6 listings and 5 completed claims.  
**Business insight:** Select cities for operational hubs and local campaigns.  
**Recommended solution:** Build operating hubs in high-volume cities and launch demand-generation campaigns in cities with supply but weak claim completion.  
**Success KPI:** Listings, claims, and completed claims by city  

## 7. Food-type supply and demand match

**Category:** Demand Planning  
**Priority:** High  
**Decision owner:** Marketplace Operations  
**Problem statement:** Does the available food-type mix match receiver demand?  
**Live finding:** Vegetarian has the strongest demand intensity at 1.04 claims per listing.  
**Business insight:** Adjust provider sourcing toward food types with high demand.  
**Recommended solution:** Recruit supply for high-demand food types and improve receiver awareness for food types with high supply but weaker demand.  
**Success KPI:** Claims per listing and completion rate by food type  

## 8. Food-item demand ranking

**Category:** Demand Planning  
**Priority:** Medium  
**Decision owner:** Provider Partnerships  
**Problem statement:** Which food items attract the most receiver demand?  
**Live finding:** Fish has the strongest demand intensity with 1.17 claims per listing.  
**Business insight:** Guide providers on the food items most likely to be redistributed.  
**Recommended solution:** Share demand rankings with providers and prioritize collection capacity for frequently requested food categories.  
**Success KPI:** Claims per food-item listing  

## 9. Provider fulfillment reliability

**Category:** Partner Management  
**Priority:** High  
**Decision owner:** Provider Partnerships  
**Problem statement:** Which providers reliably convert claims into completed distributions?  
**Live finding:** Barry Group leads with 5 completed claims and a 71.4% completion rate.  
**Business insight:** Recognize reliable partners and intervene with underperforming partners.  
**Recommended solution:** Create provider scorecards, preferred-partner recognition, and corrective support for partners with repeated cancellations.  
**Success KPI:** Completed claims and provider completion rate  

## 10. Claim conversion funnel

**Category:** Marketplace Operations  
**Priority:** Critical  
**Decision owner:** Marketplace Operations  
**Problem statement:** What proportion of claims completes, remains pending, or gets cancelled?  
**Live finding:** Completed claims represent 33.9%, while cancellations represent 33.6%.  
**Business insight:** Identify the largest source of claim-process loss.  
**Recommended solution:** Set status service-level agreements, automate reminders, and require cancellation reasons to improve claim conversion.  
**Success KPI:** Completed, pending, and cancelled claim percentages  

## 11. Distribution reach across receivers

**Category:** Social Impact  
**Priority:** Medium  
**Decision owner:** Impact Measurement  
**Problem statement:** How widely is completed food distribution reaching the receiver network?  
**Live finding:** 293 of 1,000 receivers have a completed claim, a reach rate of 29.3%.  
**Business insight:** Measure whether impact is broad or concentrated among a small group.  
**Recommended solution:** Track claimed quantity in future transactions and expand outreach to registered receivers with no completed claims.  
**Success KPI:** Active receivers and referenced completed quantity  

**Data limitation:** The source data has no Claim_Quantity. Referenced quantity uses the full food listing quantity and can overstate actual distribution.

## 12. Meal-type demand and conversion

**Category:** Demand Planning  
**Priority:** Medium  
**Decision owner:** Marketplace Operations  
**Problem statement:** Which meal types receive demand, and which convert successfully?  
**Live finding:** Breakfast receives the most demand with 278 claims and a 34.2% completion rate.  
**Business insight:** Plan collection schedules and receiver notifications by meal type.  
**Recommended solution:** Schedule pickups and alerts around the most demanded meal types while investigating low-conversion meal categories.  
**Success KPI:** Claims and completion rate by meal type  

## 13. Provider donation volume and utilization

**Category:** Partner Management  
**Priority:** High  
**Decision owner:** Provider Partnerships  
**Problem statement:** Do high-volume providers also generate successful distributions?  
**Live finding:** Barry Group leads donated volume with 179 units and 5 completed claims.  
**Business insight:** Avoid measuring partner value only by donated quantity.  
**Recommended solution:** Use a balanced provider scorecard combining volume with completed distribution and target promotion where high-volume donations remain unclaimed.  
**Success KPI:** Donated quantity, claims, and completed claims per provider  

## 14. Unclaimed inventory waste risk

**Category:** Waste Prevention  
**Priority:** Critical  
**Decision owner:** Dispatch Operations  
**Problem statement:** Which listings received no receiver interest and risk becoming waste?  
**Live finding:** The query identified 353 high-priority unclaimed listings in the displayed action list.  
**Business insight:** Trigger redistribution before unclaimed food expires.  
**Recommended solution:** Send escalating alerts, broaden the receiver radius, and bundle low-interest items into coordinated pickups.  
**Success KPI:** Unclaimed listings and unclaimed quantity  

## 15. Post-expiry claim compliance

**Category:** Food Safety  
**Priority:** Critical  
**Decision owner:** Compliance  
**Problem statement:** Are claims being submitted after the food expiry date?  
**Live finding:** 38 claims were submitted after expiry, including 10 completed claims.  
**Business insight:** Prevent unsafe or invalid food-claim transactions.  
**Recommended solution:** Block expired listings automatically, remove them from search, and alert compliance when any post-expiry claim is detected.  
**Success KPI:** Claims submitted after expiry  

## 16. Pending-claim aging and SLA breach

**Category:** Marketplace Operations  
**Priority:** Critical  
**Decision owner:** Marketplace Operations  
**Problem statement:** Which pending claims have remained unresolved beyond the service SLA?  
**Live finding:** 325 pending claims require review; the oldest has remained pending for 468 days.  
**Business insight:** Escalate stale pending claims before food becomes unusable.  
**Recommended solution:** Introduce 2-hour reminders, 24-hour escalation, and automatic release of inventory when a receiver does not confirm.  
**Success KPI:** Pending claims older than 24 hours  

## 17. Cancellation risk by provider segment

**Category:** Partner Management  
**Priority:** High  
**Decision owner:** Provider Partnerships  
**Problem statement:** Which provider types experience the highest claim cancellation rate?  
**Live finding:** Catering Service has the highest cancellation rate at 35.2%.  
**Business insight:** Target process improvements at the highest-risk partner segments.  
**Recommended solution:** Analyze cancellation reasons by provider segment, improve listing accuracy, and confirm pickup readiness before publishing.  
**Success KPI:** Cancellation rate by provider type  

## 18. Claim timing versus expiry window

**Category:** Waste Prevention  
**Priority:** High  
**Decision owner:** Dispatch Operations  
**Problem statement:** How much time remains before expiry when receivers submit claims?  
**Live finding:** 38 claims were submitted after expiry; short-expiry claims need urgency-based handling.  
**Business insight:** Set urgency rules based on remaining shelf life.  
**Recommended solution:** Use urgency badges and faster notifications for listings with two days or less remaining before expiry.  
**Success KPI:** Claims by days remaining before expiry  

## 19. City supply-to-demand utilization

**Category:** Network Planning  
**Priority:** High  
**Decision owner:** Regional Operations  
**Problem statement:** Which cities have strong food supply but weak receiver claim activity?  
**Live finding:** Jimmyberg shows weak demand utilization at 0 claims per listing.  
**Business insight:** Target local receiver outreach and redistribution routes.  
**Recommended solution:** Promote listings to nearby receivers and create cross-city distribution routes for locations with weak claims per listing.  
**Success KPI:** Claims per listing by city  

## 20. Receiver-segment success rate

**Category:** Receiver Success  
**Priority:** High  
**Decision owner:** Receiver Partnerships  
**Problem statement:** Which receiver types successfully complete claims, and which need support?  
**Live finding:** Charity has the highest receiver-segment completion rate at 35.8%.  
**Business insight:** Design differentiated engagement for NGOs, charities, shelters, and individuals.  
**Recommended solution:** Offer segment-specific onboarding, pickup support, and communication channels to improve completion for lower-performing receiver groups.  
**Success KPI:** Claim completion and cancellation rate by receiver type  

## 21. Oversubscription and duplicate completion risk

**Category:** Inventory Control  
**Priority:** Critical  
**Decision owner:** Product and Data  
**Problem statement:** Are multiple claims being completed against the same food listing?  
**Live finding:** 49 food listings have multiple completed claims; the highest observed count is 3 completions for one listing.  
**Business insight:** Protect inventory integrity and prevent double allocation.  
**Recommended solution:** Add transaction-level Claim_Quantity and Remaining_Quantity fields, lock inventory during confirmation, and prevent completion beyond available quantity.  
**Success KPI:** Listings with multiple completed claims  
