// Country labels and research links only. Observations are sourced separately.
const ECON_DATA = {
  "countries": {
    "saudi-arabia": {
      "name": "Saudi Arabia",
      "code": "SAU",
      "flag": "🇸🇦",
      "region": "GCC",
      "currency": "SAR",
      "dsge": {
        "status": "available",
        "modelType": "A model with oil income, foreign workers and zakat",
        "linkPath": "theory/dsge_saudi_arabia.html",
        "calibrationDate": "2025-Q3"
      }
    },
    "turkey": {
      "name": "Turkey",
      "code": "TUR",
      "flag": "🇹🇷",
      "region": "Middle East/Europe",
      "currency": "TRY",
      "dsge": {
        "status": "available",
        "modelType": "A model with the exchange rate, inflation and debt in dollars",
        "linkPath": "theory/dsge_turkey.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "indonesia": {
      "name": "Indonesia",
      "code": "IDN",
      "flag": "🇮🇩",
      "region": "Southeast Asia",
      "currency": "IDR",
      "dsge": {
        "status": "available",
        "modelType": "A model with exports of raw materials, currency reserves and public building works",
        "linkPath": "theory/dsge_indonesia.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "malaysia": {
      "name": "Malaysia",
      "code": "MYS",
      "flag": "🇲🇾",
      "region": "Southeast Asia",
      "currency": "MYR",
      "dsge": {
        "status": "available",
        "modelType": "A model with Islamic and conventional banks, and exports of electronics",
        "linkPath": "theory/dsge_malaysia.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "pakistan": {
      "name": "Pakistan",
      "code": "PAK",
      "flag": "🇵🇰",
      "region": "South Asia",
      "currency": "PKR",
      "videos": [
        {
          "title": "What did Pakistan get from Sui gas? (Urdu video)",
          "linkPath": "ur/blog/sui-gas-explainer.html"
        }
      ],
      "dsge": {
        "status": "available",
        "modelType": "A model with IMF programmes, public debt, foreign loans and farming",
        "linkPath": "theory/dsge_pakistan.html",
        "calibrationDate": "2025-Q4",
        "transitionAnalysis": {
          "status": "available",
          "title": "Pakistan's Islamic Economic Transition: what an economy without interest would require",
          "scenarios": [
            "Gradual (15-year)",
            "Accelerated (7-year)",
            "Shock (3-year)"
          ],
          "linkPath": "theory/pakistan_transition.html"
        }
      }
    },
    "nigeria": {
      "name": "Nigeria",
      "code": "NGA",
      "flag": "🇳🇬",
      "region": "Sub-Saharan Africa",
      "currency": "NGN",
      "dsge": {
        "status": "available",
        "modelType": "A model with oil income, the exchange rate and food prices",
        "linkPath": "theory/dsge_nigeria.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "uae": {
      "name": "United Arab Emirates",
      "code": "ARE",
      "flag": "🇦🇪",
      "region": "GCC",
      "currency": "AED",
      "dsge": {
        "status": "available",
        "modelType": "A model with trade through its ports, a currency tied to the dollar, and Islamic banks",
        "linkPath": "theory/dsge_uae.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "egypt": {
      "name": "Egypt",
      "code": "EGY",
      "flag": "🇪🇬",
      "region": "MENA",
      "currency": "EGP",
      "dsge": {
        "status": "available",
        "modelType": "A model with the exchange rate, public debt and income from the Suez Canal",
        "linkPath": "theory/dsge_egypt.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "qatar": {
      "name": "Qatar",
      "code": "QAT",
      "flag": "🇶🇦",
      "region": "GCC",
      "currency": "QAR",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with LNG sector",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "kuwait": {
      "name": "Kuwait",
      "code": "KWT",
      "flag": "🇰🇼",
      "region": "GCC",
      "currency": "KWD",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with oil-dominated fiscal",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "bahrain": {
      "name": "Bahrain",
      "code": "BHR",
      "flag": "🇧🇭",
      "region": "GCC",
      "currency": "BHD",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with financial hub",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "oman": {
      "name": "Oman",
      "code": "OMN",
      "flag": "🇴🇲",
      "region": "GCC",
      "currency": "OMR",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with resource transition",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "morocco": {
      "name": "Morocco",
      "code": "MAR",
      "flag": "🇲🇦",
      "region": "North Africa",
      "currency": "MAD",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with agricultural vulnerability",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "jordan": {
      "name": "Jordan",
      "code": "JOR",
      "flag": "🇯🇴",
      "region": "MENA",
      "currency": "JOD",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with aid-dependent small economy",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "iraq": {
      "name": "Iraq",
      "code": "IRQ",
      "flag": "🇮🇶",
      "region": "MENA",
      "currency": "IQD",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with post-conflict reconstruction",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "algeria": {
      "name": "Algeria",
      "code": "DZA",
      "flag": "🇩🇿",
      "region": "North Africa",
      "currency": "DZD",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with hydrocarbon transition",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "tunisia": {
      "name": "Tunisia",
      "code": "TUN",
      "flag": "🇹🇳",
      "region": "North Africa",
      "currency": "TND",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with dual-track economy",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "bangladesh": {
      "name": "Bangladesh",
      "code": "BGD",
      "flag": "🇧🇩",
      "region": "South Asia",
      "currency": "BDT",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with export-led development",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "iran": {
      "name": "Iran",
      "code": "IRN",
      "flag": "🇮🇷",
      "region": "Middle East",
      "currency": "IRR",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with sanctions regime",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "kazakhstan": {
      "name": "Kazakhstan",
      "code": "KAZ",
      "flag": "🇰🇿",
      "region": "Central Asia",
      "currency": "KZT",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with resource-rich transition",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "senegal": {
      "name": "Senegal",
      "code": "SEN",
      "flag": "🇸🇳",
      "region": "West Africa",
      "currency": "XOF",
      "dsge": {
        "status": "planned",
        "modelType": "Open-economy NK with new oil producer",
        "linkPath": null,
        "calibrationDate": null
      }
    }
  }
};
if (typeof module !== "undefined" && module.exports) module.exports = ECON_DATA;
