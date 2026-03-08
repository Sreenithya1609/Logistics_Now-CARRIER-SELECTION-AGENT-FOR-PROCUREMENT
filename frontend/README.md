# Carrier Selection Agent - React Frontend

A modern, professional React frontend for the Carrier Selection Agent with authentication, navigation, and full API integration.

## Features

- ✅ **User Authentication** - Login system with demo credentials
- ✅ **Responsive Navigation** - Sidebar navigation with mobile support
- ✅ **Dashboard** - Overview with statistics and quick actions
- ✅ **Carrier Recommendation** - Interactive form with real-time API integration
- ✅ **History** - View past recommendations
- ✅ **Analytics** - Charts and insights
- ✅ **Settings** - User preferences and configuration
- ✅ **Material-UI** - Professional, modern UI components
- ✅ **Charts** - Recharts for data visualization

## Prerequisites

- Node.js 14+ and npm
- FastAPI backend running on http://localhost:8000

## Installation

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start the Development Server

```bash
npm start
```

The app will open at http://localhost:3000

## Demo Credentials

```
Username: demo
Password: demo123
```

## Project Structure

```
frontend/
├── public/
│   ├── index.html
│   └── manifest.json
├── src/
│   ├── components/
│   │   ├── Login.js          # Login page
│   │   ├── Layout.js         # Main layout with navigation
│   │   └── Dashboard.js      # Dashboard component
│   ├── pages/
│   │   ├── CarrierRecommendation.js  # Main recommendation page
│   │   ├── History.js        # Recommendation history
│   │   ├── Analytics.js      # Analytics dashboard
│   │   └── Settings.js       # User settings
│   ├── App.js                # Main app with routing
│   ├── index.js              # Entry point
│   └── index.css             # Global styles
├── package.json
└── README.md
```

## Pages

### 1. Login (`/login`)
- User authentication
- Demo credentials provided
- Redirects to dashboard on success

### 2. Dashboard (`/dashboard`)
- Overview statistics
- Quick actions
- System status
- Getting started guide

### 3. Get Recommendation (`/recommend`)
- Shipment details form
- Priority weight sliders
- Real-time API integration
- Results display with:
  - Recommended carrier
  - Carrier comparison table
  - Feature importance chart

### 4. History (`/history`)
- Past recommendations
- Sortable table
- Filter options

### 5. Analytics (`/analytics`)
- Performance trends
- Carrier usage charts
- Monthly statistics

### 6. Settings (`/settings`)
- Profile information
- Preferences
- Default priority weights

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000`.

### Endpoints Used:
- `POST /recommend_carrier` - Get carrier recommendations

### Request Format:
```json
{
  "lane_id": "Los_Angeles_CA_to_New_York_NY",
  "origin": "Los Angeles, CA",
  "destination": "New York, NY",
  "shipment_date": "2026-03-07T00:00:00Z",
  "priority_weights": {
    "cost_priority": 0.4,
    "reliability_priority": 0.4,
    "risk_priority": 0.2
  }
}
```

## Technologies Used

- **React 18** - UI framework
- **React Router 6** - Navigation
- **Material-UI 5** - UI components
- **Recharts** - Data visualization
- **Axios** - HTTP client
- **date-fns** - Date utilities

## Development

### Available Scripts

```bash
# Start development server
npm start

# Build for production
npm run build

# Run tests
npm test

# Eject configuration (one-way operation)
npm run eject
```

### Environment Variables

Create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://localhost:8000
```

## Building for Production

```bash
npm run build
```

This creates an optimized production build in the `build/` folder.

## Deployment

### Option 1: Serve with Node.js

```bash
npm install -g serve
serve -s build -p 3000
```

### Option 2: Deploy to Netlify/Vercel

1. Connect your repository
2. Set build command: `npm run build`
3. Set publish directory: `build`

## Customization

### Theme

Edit the theme in `src/App.js`:

```javascript
const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
});
```

### API URL

Update the API URL in `src/pages/CarrierRecommendation.js`:

```javascript
const response = await axios.post('YOUR_API_URL/recommend_carrier', requestData);
```

## Troubleshooting

### CORS Issues

If you encounter CORS errors, ensure the FastAPI backend has CORS enabled for `http://localhost:3000`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### API Connection Errors

1. Verify the FastAPI backend is running: `http://localhost:8000/health`
2. Check the browser console for error messages
3. Ensure the API URL is correct in the code

## Features Roadmap

- [ ] Real authentication with JWT
- [ ] Export recommendations to PDF/CSV
- [ ] Advanced filtering and search
- [ ] Real-time notifications
- [ ] Multi-language support
- [ ] Dark mode
- [ ] Batch recommendations
- [ ] Historical trends comparison

## Support

For issues or questions:
1. Check the browser console for errors
2. Verify the API is running
3. Review the API documentation at http://localhost:8000/docs

## License

This project is part of the Carrier Selection Agent system.

---

**Status:** ✅ Production Ready  
**Version:** 1.0.0  
**Last Updated:** March 7, 2026
