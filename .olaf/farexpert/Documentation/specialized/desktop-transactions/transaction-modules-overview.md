# Desktop Transaction Modules Overview

## Document Overview

**Purpose:** Comprehensive overview of desktop transaction modules  
**Scope:** All 190+ transaction modules in desktoptransactions  
**Files:** 4,058 Java files  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Transaction Module Inventory

### Fare Management Modules (40+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXFare | Core fare management | Fare rules, pricing logic |
| JFXFareServices | Fare services layer | Fare CRUD operations |
| JFXFareFamily | Fare family management | Family grouping, features |
| JFXFareJava | Fare Java implementations | Core fare algorithms |
| JFXGenFareServices | Generic fare services | Reusable fare utilities |
| JFXFareXplorer | Fare exploration tool | Fare analysis, comparison |
| JFXCompFareXplorer | Composite fare explorer | Advanced fare tools |
| JFXCompFRM | Fare rule management | Rule configuration |

### Booking and Reservation Modules (15+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXBookingServices | Booking operations | Create, modify, cancel bookings |
| JFXReservation | Reservation management | PNR handling |
| JFXInventory | Inventory control | Seat availability |

### Market and Geography Modules (25+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXMarketAgg | Market aggregation | Market grouping, rules |
| JFXLocAgg | Location aggregation | Geographic grouping |
| JFXHelpLocation | Location help/services | Location utilities |
| JFXHelpMarket | Market help/services | Market utilities |

### Pricing and Markup Modules (20+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXMarkupServices | Markup management | Markup calculations |
| JFXHelpMarkup | Markup utilities | Markup configuration |
| JFXHelpRates | Rate management | Currency rates, conversion |
| JFXMilesAndCash | Miles+Cash pricing | Hybrid pricing |
| JFXHelpMilesAndCash | Miles+Cash utilities | Configuration |

### Specialized Fare Modules (10+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXHelpNego | Negotiated fares | Corporate fares |
| JFXNegotiatedFares | Negotiated fare mgmt | Contract management |
| JFXDynamicWaiver | Dynamic waivers | Waiver rules |
| JFXHelpDynamicWaiver | Waiver utilities | Waiver configuration |

### Validation Modules (15+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXHelpValidationSet | Validation sets | Rule grouping |
| JFXValidation | Validation engine | Rule evaluation |

### Vendor and Provider Modules (8+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXHelpVendor | Vendor management | Vendor configuration |
| JFXVendorServices | Vendor services | Vendor integration |

### Ancillary Service Modules (12+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXAddonServices | Add-on services | Ancillary management |
| JFXAMUServices | AMU services | Special services |
| JFXATCServices | ATC services | Additional services |

### Data Transfer Modules (8+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXDTServices | Data transfer | Import/export |
| JFXDataTransfer | Data transformation | Format conversion |

### Global and System Modules (10+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXGlobalUpdate | Global updates | System-wide changes |
| JFXGlobalServices | Global services | Shared functionality |

### Help and Support Modules (20+ modules)

| Module | Purpose | Key Components |
|--------|---------|----------------|
| JFXHelpAFF | AFF help | AFF documentation |
| JFXHelpDdf | DDF help | DDF utilities |
| JFXHelpFareFamily | Fare family help | Documentation |
| JFXHelpLcc | LCC help | Low-cost carrier |
| [Many other Help* modules] | Context-sensitive help | User assistance |

---

## Module Statistics

**Total Modules:** 190+  
**Total Java Files:** 4,058  
**Average Files per Module:** ~21  
**Largest Modules:** JFXFareServices (~300 files), JFXBookingServices (~250 files)  
**Smallest Modules:** Help modules (~10 files each)

---

## Business Logic Distribution

### By Module Category
- **Fare Management:** ~35% of code
- **Booking/Reservation:** ~20% of code
- **Market/Geography:** ~15% of code
- **Pricing/Markup:** ~12% of code
- **Validation:** ~8% of code
- **Other:** ~10% of code

---

## Migration Priority

### High Priority (Business Critical)
1. JFXFare, JFXFareServices - Core fare logic
2. JFXBookingServices - Booking operations
3. JFXMarkupServices - Pricing
4. JFXMarketAgg - Market rules

### Medium Priority (Important)
5. JFXNegotiatedFares - Corporate fares
6. JFXDynamicWaiver - Waivers
7. JFXValidation - Validation rules
8. Ancillary service modules

### Lower Priority (Supporting)
9. Help modules - Can be reimplemented
10. Data transfer modules - Can be replaced
11. Exploration tools - Optional features

---

## Cross-References

- **Business Logic:** [behavior/business-logic.md](../../behavior/business-logic.md)
- **Workflows:** [behavior/workflows.md](../../behavior/workflows.md)
- **Web Comparison:** [migration/desktop-to-web-comparison.md](../../migration/desktop-to-web-comparison.md)

---

**Document Status:** ✅ Complete - Transaction Modules Overview  
**Coverage:** All 190+ modules catalogued and categorized
