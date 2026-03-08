import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Grid,
  Slider,
  Alert,
  CircularProgress,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';
import { LocalShipping, TrendingUp } from '@mui/icons-material';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import axios from 'axios';

function CarrierRecommendation() {
  const [formData, setFormData] = useState({
    origin: 'Los Angeles, CA',
    destination: 'New York, NY',
    shipmentDate: new Date().toISOString().split('T')[0],
  });

  const [weights, setWeights] = useState({
    cost: 40,
    reliability: 40,
    risk: 20,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleWeightChange = (name) => (event, newValue) => {
    setWeights({
      ...weights,
      [name]: newValue,
    });
  };

  const normalizeWeights = () => {
    const total = weights.cost + weights.reliability + weights.risk;
    return {
      cost_priority: weights.cost / total,
      reliability_priority: weights.reliability / total,
      risk_priority: weights.risk / total,
    };
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const normalizedWeights = normalizeWeights();
      const laneId = `${formData.origin.replace(/[^a-zA-Z]/g, '_')}_to_${formData.destination.replace(/[^a-zA-Z]/g, '_')}`;
      
      const requestData = {
        lane_id: laneId,
        origin: formData.origin,
        destination: formData.destination,
        shipment_date: `${formData.shipmentDate}T00:00:00Z`,
        priority_weights: normalizedWeights,
      };

      const response = await axios.post('http://localhost:8000/recommend_carrier', requestData);
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to get recommendation');
    } finally {
      setLoading(false);
    }
  };

  const formatFeatureImportance = (featureExplanation) => {
    return Object.entries(featureExplanation).map(([key, value]) => ({
      name: key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
      importance: value * 100,
    })).sort((a, b) => b.importance - a.importance);
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Get Carrier Recommendation
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Enter your shipment details and priorities to get AI-powered carrier recommendations
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Shipment Details
            </Typography>
            <Box component="form" onSubmit={handleSubmit}>
              <TextField
                fullWidth
                label="Origin"
                name="origin"
                value={formData.origin}
                onChange={handleInputChange}
                margin="normal"
                required
              />
              <TextField
                fullWidth
                label="Destination"
                name="destination"
                value={formData.destination}
                onChange={handleInputChange}
                margin="normal"
                required
              />
              <TextField
                fullWidth
                label="Shipment Date"
                name="shipmentDate"
                type="date"
                value={formData.shipmentDate}
                onChange={handleInputChange}
                margin="normal"
                required
                InputLabelProps={{
                  shrink: true,
                }}
              />

              <Typography variant="h6" gutterBottom fontWeight="bold" sx={{ mt: 3 }}>
                Priority Weights
              </Typography>
              
              <Box sx={{ mt: 2 }}>
                <Typography gutterBottom>
                  Cost Priority: {weights.cost}%
                </Typography>
                <Slider
                  value={weights.cost}
                  onChange={handleWeightChange('cost')}
                  valueLabelDisplay="auto"
                  min={0}
                  max={100}
                />
              </Box>

              <Box sx={{ mt: 2 }}>
                <Typography gutterBottom>
                  Reliability Priority: {weights.reliability}%
                </Typography>
                <Slider
                  value={weights.reliability}
                  onChange={handleWeightChange('reliability')}
                  valueLabelDisplay="auto"
                  min={0}
                  max={100}
                />
              </Box>

              <Box sx={{ mt: 2 }}>
                <Typography gutterBottom>
                  Risk Priority: {weights.risk}%
                </Typography>
                <Slider
                  value={weights.risk}
                  onChange={handleWeightChange('risk')}
                  valueLabelDisplay="auto"
                  min={0}
                  max={100}
                />
              </Box>

              <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
                <Typography variant="body2" fontWeight="bold">
                  Normalized Weights:
                </Typography>
                <Typography variant="body2">
                  Cost: {((weights.cost / (weights.cost + weights.reliability + weights.risk)) * 100).toFixed(1)}%
                </Typography>
                <Typography variant="body2">
                  Reliability: {((weights.reliability / (weights.cost + weights.reliability + weights.risk)) * 100).toFixed(1)}%
                </Typography>
                <Typography variant="body2">
                  Risk: {((weights.risk / (weights.cost + weights.reliability + weights.risk)) * 100).toFixed(1)}%
                </Typography>
              </Box>

              <Button
                type="submit"
                variant="contained"
                fullWidth
                size="large"
                startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <LocalShipping />}
                disabled={loading}
                sx={{ mt: 3 }}
              >
                {loading ? 'Analyzing...' : 'Get Recommendation'}
              </Button>
            </Box>
          </Paper>
        </Grid>

        <Grid item xs={12} md={8}>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          {result && (
            <>
              <Paper sx={{ p: 3, mb: 3 }}>
                <Typography variant="h6" gutterBottom fontWeight="bold">
                  Recommended Carrier
                </Typography>
                <Card elevation={0} sx={{ bgcolor: 'primary.light', color: 'primary.contrastText' }}>
                  <CardContent>
                    <Typography variant="h4" fontWeight="bold">
                      {result.recommended_carrier}
                    </Typography>
                    <Typography variant="h6">
                      Overall Score: {result.overall_score.toFixed(3)}
                    </Typography>
                    <Grid container spacing={2} sx={{ mt: 1 }}>
                      <Grid item xs={4}>
                        <Typography variant="body2">SLA Probability</Typography>
                        <Typography variant="h6">{(result.sla_probability * 100).toFixed(1)}%</Typography>
                      </Grid>
                      <Grid item xs={4}>
                        <Typography variant="body2">Expected Cost</Typography>
                        <Typography variant="h6">${result.expected_cost.toFixed(2)}</Typography>
                      </Grid>
                      <Grid item xs={4}>
                        <Typography variant="body2">Risk Score</Typography>
                        <Typography variant="h6">{(result.risk_score * 100).toFixed(1)}%</Typography>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>
              </Paper>

              <Paper sx={{ p: 3, mb: 3 }}>
                <Typography variant="h6" gutterBottom fontWeight="bold">
                  Carrier Comparison
                </Typography>
                <TableContainer>
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Rank</TableCell>
                        <TableCell>Carrier</TableCell>
                        <TableCell align="right">Overall Score</TableCell>
                        <TableCell align="right">SLA</TableCell>
                        <TableCell align="right">Cost</TableCell>
                        <TableCell align="right">Risk</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {result.carrier_ranking.map((carrier) => (
                        <TableRow key={carrier.carrier_id}>
                          <TableCell>
                            <Chip 
                              label={carrier.rank} 
                              color={carrier.rank === 1 ? 'primary' : 'default'}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>{carrier.carrier_name}</TableCell>
                          <TableCell align="right">{carrier.overall_score.toFixed(3)}</TableCell>
                          <TableCell align="right">{(carrier.sla_probability * 100).toFixed(1)}%</TableCell>
                          <TableCell align="right">${carrier.expected_cost.toFixed(2)}</TableCell>
                          <TableCell align="right">{(carrier.risk_score * 100).toFixed(1)}%</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </Paper>

              <Paper sx={{ p: 3 }}>
                <Typography variant="h6" gutterBottom fontWeight="bold">
                  Feature Importance
                </Typography>
                <Typography variant="body2" color="text.secondary" paragraph>
                  Factors that influenced this recommendation
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={formatFeatureImportance(result.feature_explanation)}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                    <YAxis label={{ value: 'Importance (%)', angle: -90, position: 'insideLeft' }} />
                    <Tooltip />
                    <Bar dataKey="importance" fill="#1976d2" />
                  </BarChart>
                </ResponsiveContainer>
              </Paper>
            </>
          )}

          {!result && !loading && (
            <Paper sx={{ p: 5, textAlign: 'center' }}>
              <TrendingUp sx={{ fontSize: 80, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                Enter shipment details and click "Get Recommendation" to see results
              </Typography>
            </Paper>
          )}
        </Grid>
      </Grid>
    </Box>
  );
}

export default CarrierRecommendation;
