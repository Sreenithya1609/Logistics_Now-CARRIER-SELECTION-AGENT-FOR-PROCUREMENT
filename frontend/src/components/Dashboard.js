import React, { useState, useEffect } from 'react';
import {
  Grid,
  Paper,
  Typography,
  Box,
  Card,
  CardContent,
  Button,
} from '@mui/material';
import {
  TrendingUp,
  LocalShipping,
  AttachMoney,
  Warning,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';

function Dashboard({ user }) {
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    totalRecommendations: 0,
    avgSLA: 0,
    avgCost: 0,
    avgRisk: 0,
  });

  useEffect(() => {
    // Mock stats - replace with real API call
    setStats({
      totalRecommendations: 127,
      avgSLA: 92.5,
      avgCost: 1250,
      avgRisk: 18.3,
    });
  }, []);

  const StatCard = ({ title, value, icon, color, suffix = '' }) => (
    <Card elevation={2}>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Box>
            <Typography color="text.secondary" gutterBottom variant="body2">
              {title}
            </Typography>
            <Typography variant="h4" component="div" fontWeight="bold">
              {value}{suffix}
            </Typography>
          </Box>
          <Box
            sx={{
              bgcolor: `${color}.light`,
              borderRadius: 2,
              p: 1.5,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Welcome back, {user?.name || user?.username}!
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Here's an overview of your carrier selection activity
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Recommendations"
            value={stats.totalRecommendations}
            icon={<LocalShipping sx={{ fontSize: 40, color: 'primary.main' }} />}
            color="primary"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Avg SLA Probability"
            value={stats.avgSLA}
            icon={<TrendingUp sx={{ fontSize: 40, color: 'success.main' }} />}
            color="success"
            suffix="%"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Avg Expected Cost"
            value={`$${stats.avgCost}`}
            icon={<AttachMoney sx={{ fontSize: 40, color: 'info.main' }} />}
            color="info"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Avg Risk Score"
            value={stats.avgRisk}
            icon={<Warning sx={{ fontSize: 40, color: 'warning.main' }} />}
            color="warning"
            suffix="%"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Quick Actions
            </Typography>
            <Grid container spacing={2} sx={{ mt: 1 }}>
              <Grid item xs={12} sm={6}>
                <Button
                  variant="contained"
                  fullWidth
                  size="large"
                  startIcon={<LocalShipping />}
                  onClick={() => navigate('/recommend')}
                  sx={{ py: 2 }}
                >
                  Get Carrier Recommendation
                </Button>
              </Grid>
              <Grid item xs={12} sm={6}>
                <Button
                  variant="outlined"
                  fullWidth
                  size="large"
                  startIcon={<TrendingUp />}
                  onClick={() => navigate('/analytics')}
                  sx={{ py: 2 }}
                >
                  View Analytics
                </Button>
              </Grid>
            </Grid>
          </Paper>
        </Grid>

        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              System Status
            </Typography>
            <Box sx={{ mt: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Box
                  sx={{
                    width: 12,
                    height: 12,
                    borderRadius: '50%',
                    bgcolor: 'success.main',
                    mr: 1,
                  }}
                />
                <Typography variant="body2">API: Online</Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Box
                  sx={{
                    width: 12,
                    height: 12,
                    borderRadius: '50%',
                    bgcolor: 'success.main',
                    mr: 1,
                  }}
                />
                <Typography variant="body2">Models: Ready</Typography>
              </Box>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Box
                  sx={{
                    width: 12,
                    height: 12,
                    borderRadius: '50%',
                    bgcolor: 'success.main',
                    mr: 1,
                  }}
                />
                <Typography variant="body2">Feature Store: Connected</Typography>
              </Box>
            </Box>
          </Paper>
        </Grid>

        <Grid item xs={12}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Getting Started
            </Typography>
            <Typography variant="body2" color="text.secondary" paragraph>
              The Carrier Selection Agent uses AI to help you choose the optimal carrier for your shipments.
              Here's how to get started:
            </Typography>
            <Box component="ol" sx={{ pl: 2 }}>
              <Typography component="li" variant="body2" paragraph>
                Click "Get Carrier Recommendation" to start a new recommendation
              </Typography>
              <Typography component="li" variant="body2" paragraph>
                Enter your shipment details (origin, destination, date)
              </Typography>
              <Typography component="li" variant="body2" paragraph>
                Adjust priority weights based on your needs (cost, reliability, risk)
              </Typography>
              <Typography component="li" variant="body2" paragraph>
                Review the AI-powered recommendations with detailed scores and explanations
              </Typography>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;
