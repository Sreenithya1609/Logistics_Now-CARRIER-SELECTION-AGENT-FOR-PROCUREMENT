import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  TextField,
  Button,
  Grid,
  Divider,
  Switch,
  FormControlLabel,
} from '@mui/material';
import { Save } from '@mui/icons-material';

function Settings({ user }) {
  const [settings, setSettings] = useState({
    name: user?.name || '',
    email: user?.email || '',
    notifications: true,
    autoSave: false,
    defaultCostPriority: 40,
    defaultReliabilityPriority: 40,
    defaultRiskPriority: 20,
  });

  const handleChange = (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value;
    setSettings({
      ...settings,
      [e.target.name]: value,
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // Save settings - replace with real API call
    alert('Settings saved successfully!');
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Settings
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Manage your account and preferences
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Profile Information
            </Typography>
            <Box component="form" onSubmit={handleSubmit}>
              <TextField
                fullWidth
                label="Name"
                name="name"
                value={settings.name}
                onChange={handleChange}
                margin="normal"
              />
              <TextField
                fullWidth
                label="Email"
                name="email"
                type="email"
                value={settings.email}
                onChange={handleChange}
                margin="normal"
              />
              <TextField
                fullWidth
                label="Role"
                value={user?.role || 'procurement_user'}
                margin="normal"
                disabled
              />
              <Button
                type="submit"
                variant="contained"
                startIcon={<Save />}
                sx={{ mt: 2 }}
              >
                Save Changes
              </Button>
            </Box>
          </Paper>
        </Grid>

        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom fontWeight="bold">
              Preferences
            </Typography>
            <Box sx={{ mt: 2 }}>
              <FormControlLabel
                control={
                  <Switch
                    checked={settings.notifications}
                    onChange={handleChange}
                    name="notifications"
                  />
                }
                label="Enable notifications"
              />
              <FormControlLabel
                control={
                  <Switch
                    checked={settings.autoSave}
                    onChange={handleChange}
                    name="autoSave"
                  />
                }
                label="Auto-save recommendations"
              />
            </Box>

            <Divider sx={{ my: 3 }} />

            <Typography variant="h6" gutterBottom fontWeight="bold">
              Default Priority Weights
            </Typography>
            <TextField
              fullWidth
              label="Cost Priority (%)"
              name="defaultCostPriority"
              type="number"
              value={settings.defaultCostPriority}
              onChange={handleChange}
              margin="normal"
              inputProps={{ min: 0, max: 100 }}
            />
            <TextField
              fullWidth
              label="Reliability Priority (%)"
              name="defaultReliabilityPriority"
              type="number"
              value={settings.defaultReliabilityPriority}
              onChange={handleChange}
              margin="normal"
              inputProps={{ min: 0, max: 100 }}
            />
            <TextField
              fullWidth
              label="Risk Priority (%)"
              name="defaultRiskPriority"
              type="number"
              value={settings.defaultRiskPriority}
              onChange={handleChange}
              margin="normal"
              inputProps={{ min: 0, max: 100 }}
            />
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Settings;
