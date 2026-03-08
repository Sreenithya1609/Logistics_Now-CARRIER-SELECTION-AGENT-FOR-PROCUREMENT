import React from 'react';
import {
  Box,
  Paper,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
} from '@mui/material';

function History() {
  // Mock data - replace with real API call
  const history = [
    {
      id: 1,
      date: '2026-03-07',
      origin: 'Los Angeles, CA',
      destination: 'New York, NY',
      carrier: 'CARRIER002',
      sla: 94.9,
      cost: 1259.06,
      risk: 24.4,
    },
    {
      id: 2,
      date: '2026-03-06',
      origin: 'Chicago, IL',
      destination: 'Miami, FL',
      carrier: 'CARRIER001',
      sla: 88.7,
      cost: 1150.50,
      risk: 18.2,
    },
    {
      id: 3,
      date: '2026-03-05',
      origin: 'Seattle, WA',
      destination: 'Boston, MA',
      carrier: 'CARRIER003',
      sla: 92.3,
      cost: 1380.25,
      risk: 21.5,
    },
  ];

  return (
    <Box>
      <Typography variant="h4" gutterBottom fontWeight="bold">
        Recommendation History
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        View your past carrier recommendations
      </Typography>

      <Paper sx={{ mt: 3 }}>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Date</TableCell>
                <TableCell>Origin</TableCell>
                <TableCell>Destination</TableCell>
                <TableCell>Recommended Carrier</TableCell>
                <TableCell align="right">SLA</TableCell>
                <TableCell align="right">Cost</TableCell>
                <TableCell align="right">Risk</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {history.map((row) => (
                <TableRow key={row.id} hover>
                  <TableCell>{row.date}</TableCell>
                  <TableCell>{row.origin}</TableCell>
                  <TableCell>{row.destination}</TableCell>
                  <TableCell>
                    <Chip label={row.carrier} color="primary" size="small" />
                  </TableCell>
                  <TableCell align="right">{row.sla.toFixed(1)}%</TableCell>
                  <TableCell align="right">${row.cost.toFixed(2)}</TableCell>
                  <TableCell align="right">{row.risk.toFixed(1)}%</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Box>
  );
}

export default History;
