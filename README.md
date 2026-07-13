# AgriVision AI: Crop Disease & Market Intelligence System

An AI-powered web application that helps Indian farmers diagnose crop leaf diseases using Deep Learning, get scientific and organic treatment recommendations, and make informed financial decisions using live mandi price tracking and market intelligence (Sell vs. Hold advice).

---

## Project Folder Structure

This workspace is organized into three primary sections: `frontend`, `backend`, and `ml`.

```text
AgriVision AI/
├── backend/                  # FastAPI Application
│   ├── app/
│   │   ├── controllers/      # Route controllers (business logic)
│   │   │   ├── auth.py       # Auth controller
│   │   │   ├── predict.py    # Inference history and upload logic
│   │   │   └── market.py     # Market rates and recommendation logic
│   │   ├── models/           # Pydantic schemas and database models
│   │   │   ├── user.py
│   │   │   ├── prediction.py
│   │   │   └── market.py
│   │   ├── routes/           # FastAPI router endpoints
│   │   │   ├── auth.py
│   │   │   ├── predict.py
│   │   │   └── market.py
│   │   ├── services/         # Third-party integrations & core logic
│   │   │   ├── ml_service.py # PyTorch inference engine
│   │   │   ├── market_service.py # Agmarknet/Mock market prices
│   │   │   └── cloudinary.py # Media storage helper
│   │   ├── utils/            # Cryptography and token utilities
│   │   │   └── security.py   # JWT, password hashing, verification
│   │   ├── config.py         # Application configuration & env validation
│   │   ├── database.py       # Motor (MongoDB) connection setup
│   │   └── main.py           # FastAPI entrypoint
│   ├── .env.example          # Sample environment variables
│   └── requirements.txt      # Python dependencies for the backend
│
├── frontend/                 # React.js SPA (Vite + Tailwind CSS)
│   ├── src/
│   │   ├── assets/           # Icons, custom graphics
│   │   ├── components/       # Reusable UI widgets
│   │   │   ├── common/       # Buttons, Cards, Inputs, Toast, Loading skeletons
│   │   │   ├── dashboard/    # Recharts trends, stats cards, history lists
│   │   │   └── layout/       # Sidebar, Navbar, Footer
│   │   ├── context/          # Global React state handlers
│   │   │   ├── AuthContext.jsx
│   │   │   └── ThemeContext.jsx
│   │   ├── hooks/            # Custom hooks
│   │   │   ├── useAuth.js
│   │   │   └── useMarket.js
│   │   ├── pages/            # Page components
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   ├── History.jsx
│   │   │   ├── DiseaseDetail.jsx
│   │   │   └── Profile.jsx
│   │   ├── services/         # API client layer (Axios)
│   │   │   └── api.js
│   │   ├── utils/            # Helper formats (currency, dates)
│   │   ├── App.jsx           # Main routing & application state
│   │   ├── index.css         # Global design system & custom utilities
│   │   └── main.jsx          # React entrypoint
│   ├── index.html
│   ├── tailwind.config.js    # Tailwind customizations (colors, fonts)
│   └── package.json          # Frontend packages
│
├── ml/                       # Machine Learning Codebase
│   ├── data/                 # Dataset reference folder (ignored by git)
│   ├── models/               # Saved model checkpoints (.pth / .pt)
│   ├── notebook/             # Colab/Kaggle notebook templates
│   │   └── AgriVision_Training.ipynb
│   ├── utils/                # Preprocessing and assessment metrics
│   │   └── metrics.py        # Confusion matrix, F1 calculation
│   ├── train.py              # PyTorch Transfer Learning pipeline script
│   └── requirements.txt      # Python packages for ML training
│
└── .gitignore                # Global workspace git ignores
```
