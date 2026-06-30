# CarCompass AI — Business Requirements

**Version:** 1.0
**Owner:** Product Team
**Prepared For:** CarDekho AI-Native Take-Home Assignment

---

## 1. Executive Summary

CarCompass AI is an intelligent car recommendation platform that transforms the
traditional car discovery process into an AI-guided buying journey.

Instead of filtering hundreds of cars manually, users interact with an **AI Buying
Advisor** that understands their needs, preferences, budget, driving habits, and
future plans before recommending a personalized shortlist.

The system provides transparent reasoning, ownership cost estimation, comparison
reports, review summarization, and variant recommendations.

**Goal:** Help users move from *"I don't know what car to buy"* to *"I'm confident
in my decision."*

---

## 2. Business Problem

Current problems with car discovery:

- Thousands of variants
- Too many filters
- Information overload
- Buyers don't understand specifications
- Difficult comparison
- Hidden ownership costs
- Too many online reviews
- Lack of personalized recommendations
- No explanation behind recommendations

> Existing car portals provide search capabilities but do not solve the actual
> decision-making problem.

---

## 3. Product Vision

Become the most intelligent AI-powered automobile buying assistant capable of
understanding customer intent and recommending the best vehicle based on multiple
dimensions.

---

## 4. Business Goals

### Primary Goals
- Reduce buyer confusion
- Increase buyer confidence
- Improve recommendation accuracy
- Reduce decision time
- Improve engagement
- Increase conversion rate
- Improve user retention

### Success Metrics
- Average session duration
- Recommendation acceptance rate
- Comparison usage
- Chat completion rate
- Recommendation confidence score
- Repeat visits

---

## 5. Target Users

- First Time Buyer
- Family Buyer
- Office Commuter
- Long Distance Traveler
- Luxury Buyer
- Performance Enthusiast
- Electric Vehicle Buyer
- Budget Conscious Buyer

---

## 6. Functional Requirements

### 6.1 User Authentication
- Register
- Login
- Forgot Password
- Google Login *(Future)*
- Profile Management

### 6.2 AI Buying Conversation
The AI should dynamically interview the customer. Questions include:

| | | |
|---|---|---|
| Budget | Fuel Preference | Body Type |
| Family Size | Usage Pattern | Parking Availability |
| Safety Priority | Mileage Importance | City |
| State | Driving Experience | Transmission Preference |
| Brand Preference | Annual Running | Future Family Plans |
| Charging Availability | | |

### 6.3 Buyer Persona Generation
Generate an intelligent profile, e.g.:
- Budget Conscious
- Safety Focused
- City Driver
- Family Friendly
- High Mileage Preference

### 6.4 Personalized Recommendation Engine
Recommend **Top 3–5 cars**. Each recommendation includes:
- Match Score
- Reasons
- Pros
- Cons
- Suitable For
- Unsuitable For
- Expected Ownership Cost
- Alternative Options

### 6.5 Explainable AI
The AI must explain:
- Why this car?
- Why not another car?
- Why this variant?
- How recommendation was calculated?

### 6.6 Smart Comparison
Compare: Price · Mileage · Safety · Features · Dimensions · Performance ·
Maintenance · Resale · Ownership Cost · **Verdict**

### 6.7 AI Review Summarizer
Summarize thousands of reviews into:
- Positive
- Negative
- Common Complaints
- Overall Sentiment

### 6.8 Ownership Cost Calculator
Estimate: Fuel Cost · Insurance · Maintenance · Service · Depreciation ·
**5-Year Ownership Cost**

### 6.9 Variant Recommendation
Recommend Best Value / Luxury / Budget variant and explain feature differences.

### 6.10 Conversation Memory
Remember previous responses and update recommendations dynamically.

### 6.11 AI Report Generation
Generate a downloadable report: Buyer Profile · Recommendation · Comparison ·
Ownership Cost · Reasoning.

---

## 7. Non-Functional Requirements

| Requirement | Target |
|---|---|
| Availability | 99.9% |
| Normal API Response Time | < 300 ms |
| AI Response Time | < 5 seconds |
| Scalability | Cloud Native |
| Responsiveness | Mobile Responsive |
| Other | Accessible · Secure · Reliable · Observable |

---

## 8. User Journey

```
Landing Page
   ↓
AI Conversation
   ↓
Buyer Profile
   ↓
Recommendation
   ↓
Comparison
   ↓
Ownership Cost
   ↓
Variant Recommendation
   ↓
Save → Share → Download Report
```

---

## 9. AI Features

Natural Language Chat · Memory · Reasoning · Recommendation · Summarization ·
Semantic Search · Review Analysis · RAG · Conversation History

---

## 10. Business Rules

1. Budget should never exceed user preference.
2. Cars unavailable in the selected city should not be recommended.
3. Cars with poor safety should receive lower ranking.
4. Reviews influence recommendation score.
5. Future family plans influence vehicle size.
6. Charging availability influences EV recommendation.
7. Annual running influences fuel recommendation.

---

## 11. Future Enhancements

Dealer Integration · Test Drive Booking · Loan Calculator · Insurance Integration ·
Trade-In Valuation · Price Prediction · Image Search · Voice Assistant ·
Regional Languages · Marketplace

---

## 12. Success Criteria

- Users receive personalized recommendations.
- Recommendations are explainable.
- Users trust AI suggestions.
- Reduced decision time.
- High engagement.
- Production-ready scalable architecture.
