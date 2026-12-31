// Country labels and research links only. Observations are sourced separately.
const ECON_DATA = {
  "countries": {
    "saudi-arabia": {
      "name": "سعودی عرب",
      "code": "SAU",
      "flag": "🇸🇦",
      "region": "جی سی سی",
      "currency": "SAR",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں تیل کی آمدنی، غیر ملکی کارکن اور زکوٰۃ شامل ہیں",
        "linkPath": "theory/dsge_saudi_arabia.html",
        "calibrationDate": "2025-Q3"
      }
    },
    "turkey": {
      "name": "ترکی",
      "code": "TUR",
      "flag": "🇹🇷",
      "region": "مشرق وسطی/یورپ",
      "currency": "TRY",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں شرحِ مبادلہ، مہنگائی اور ڈالر کا قرض شامل ہیں",
        "linkPath": "theory/dsge_turkey.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "indonesia": {
      "name": "انڈونیشیا",
      "code": "IDN",
      "flag": "🇮🇩",
      "region": "جنوب مشرقی ایشیا",
      "currency": "IDR",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں خام مال کی برآمدات، زرِ مبادلہ کے ذخائر اور سرکاری تعمیرات شامل ہیں",
        "linkPath": "theory/dsge_indonesia.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "malaysia": {
      "name": "ملائیشیا",
      "code": "MYS",
      "flag": "🇲🇾",
      "region": "جنوب مشرقی ایشیا",
      "currency": "MYR",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں اسلامی اور عام بینک اور الیکٹرانکس کی برآمدات شامل ہیں",
        "linkPath": "theory/dsge_malaysia.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "pakistan": {
      "name": "پاکستان",
      "code": "PAK",
      "flag": "🇵🇰",
      "region": "جنوبی ایشیا",
      "currency": "PKR",
      "videos": [
        {
          "title": "سوئی گیس سے پاکستان کو کیا ملا؟",
          "linkPath": "ur/blog/sui-gas-explainer.html"
        }
      ],
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں آئی ایم ایف کے پروگرام، سرکاری قرض، غیر ملکی قرضے اور زراعت شامل ہیں",
        "linkPath": "theory/dsge_pakistan.html",
        "calibrationDate": "2025-Q4",
        "transitionAnalysis": {
          "status": "available",
          "title": "پاکستان میں سود کے بغیر معیشت کے لیے کیا کچھ درکار ہو گا: ایک مسودہ",
          "scenarios": [
            "بتدریج (15 سال)",
            "تیز رفتار (7 سال)",
            "جھٹکا (3 سال)"
          ],
          "linkPath": "theory/pakistan_transition.html"
        }
      }
    },
    "nigeria": {
      "name": "نائیجیریا",
      "code": "NGA",
      "flag": "🇳🇬",
      "region": "سب صحارا افریقہ",
      "currency": "NGN",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں تیل کی آمدنی، شرحِ مبادلہ اور خوراک کی قیمتیں شامل ہیں",
        "linkPath": "theory/dsge_nigeria.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "uae": {
      "name": "متحدہ عرب امارات",
      "code": "ARE",
      "flag": "🇦🇪",
      "region": "جی سی سی",
      "currency": "AED",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں بندرگاہوں کی تجارت، ڈالر سے بندھی کرنسی اور اسلامی بینک شامل ہیں",
        "linkPath": "theory/dsge_uae.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "egypt": {
      "name": "مصر",
      "code": "EGY",
      "flag": "🇪🇬",
      "region": "مینا",
      "currency": "EGP",
      "dsge": {
        "status": "available",
        "modelType": "ایسا ماڈل جس میں شرحِ مبادلہ، سرکاری قرض اور نہرِ سویز کی آمدنی شامل ہیں",
        "linkPath": "theory/dsge_egypt.html",
        "calibrationDate": "2025-Q4"
      }
    },
    "qatar": {
      "name": "قطر",
      "code": "QAT",
      "flag": "🇶🇦",
      "region": "جی سی سی",
      "currency": "QAR",
      "dsge": {
        "status": "planned",
        "modelType": "ایل این جی سیکٹر کے ساتھ اوپن اکانومی NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "kuwait": {
      "name": "کویت",
      "code": "KWT",
      "flag": "🇰🇼",
      "region": "جی سی سی",
      "currency": "KWD",
      "dsge": {
        "status": "planned",
        "modelType": "تیل کے غلبہ والے مالی سال کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "bahrain": {
      "name": "بحرین",
      "code": "BHR",
      "flag": "🇧🇭",
      "region": "جی سی سی",
      "currency": "BHD",
      "dsge": {
        "status": "planned",
        "modelType": "مالیاتی مرکز کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "oman": {
      "name": "عمان",
      "code": "OMN",
      "flag": "🇴🇲",
      "region": "جی سی سی",
      "currency": "OMR",
      "dsge": {
        "status": "planned",
        "modelType": "وسائل کی منتقلی کے ساتھ اوپن اکانومی NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "morocco": {
      "name": "مراکش",
      "code": "MAR",
      "flag": "🇲🇦",
      "region": "شمالی افریقہ",
      "currency": "MAD",
      "dsge": {
        "status": "planned",
        "modelType": "زرعی خطرے کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "jordan": {
      "name": "اردن",
      "code": "JOR",
      "flag": "🇯🇴",
      "region": "مینا",
      "currency": "JOD",
      "dsge": {
        "status": "planned",
        "modelType": "امداد پر منحصر چھوٹی معیشت کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "iraq": {
      "name": "عراق",
      "code": "IRQ",
      "flag": "🇮🇶",
      "region": "مینا",
      "currency": "IQD",
      "dsge": {
        "status": "planned",
        "modelType": "تنازعات کے بعد کی تعمیر نو کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "algeria": {
      "name": "الجزائر",
      "code": "DZA",
      "flag": "🇩🇿",
      "region": "شمالی افریقہ",
      "currency": "DZD",
      "dsge": {
        "status": "planned",
        "modelType": "ہائیڈرو کاربن ٹرانزیشن کے ساتھ اوپن اکانومی NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "tunisia": {
      "name": "تیونس",
      "code": "TUN",
      "flag": "🇹🇳",
      "region": "شمالی افریقہ",
      "currency": "TND",
      "dsge": {
        "status": "planned",
        "modelType": "ڈبل ٹریک اکانومی کے ساتھ اوپن اکانومی NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "bangladesh": {
      "name": "بنگلہ دیش",
      "code": "BGD",
      "flag": "🇧🇩",
      "region": "جنوبی ایشیا",
      "currency": "BDT",
      "dsge": {
        "status": "planned",
        "modelType": "برآمداتی ترقی کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "iran": {
      "name": "ایران",
      "code": "IRN",
      "flag": "🇮🇷",
      "region": "مشرق وسطیٰ",
      "currency": "IRR",
      "dsge": {
        "status": "planned",
        "modelType": "پابندیوں کے نظام کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "kazakhstan": {
      "name": "قازقستان",
      "code": "KAZ",
      "flag": "🇰🇿",
      "region": "وسطی ایشیا",
      "currency": "KZT",
      "dsge": {
        "status": "planned",
        "modelType": "وسائل سے بھرپور منتقلی کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    },
    "senegal": {
      "name": "سینیگال",
      "code": "SEN",
      "flag": "🇸🇳",
      "region": "مغربی افریقہ",
      "currency": "XOF",
      "dsge": {
        "status": "planned",
        "modelType": "نئے تیل پیدا کرنے والے کے ساتھ کھلی معیشت NK",
        "linkPath": null,
        "calibrationDate": null
      }
    }
  }
};
if (typeof module !== "undefined" && module.exports) module.exports = ECON_DATA;
