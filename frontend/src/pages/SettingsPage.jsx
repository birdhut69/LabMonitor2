import React, { useState } from 'react';
import { Box, Typography, Paper, TextField, Button, List, ListItem, ListItemText, IconButton, Card, CardContent, Stack } from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import Snackbar from '@mui/material/Snackbar';
import Alert from '@mui/material/Alert';

function SettingsPage() {
  const [blocklist, setBlocklist] = useState(['facebook.com', 'youtube.com']);
  const [processList, setProcessList] = useState(['chrome.exe', 'firefox.exe']);
  const [blockInput, setBlockInput] = useState('');
  const [procInput, setProcInput] = useState('');
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMsg, setSnackbarMsg] = useState('');

  const addBlock = () => {
    if (blockInput && !blocklist.includes(blockInput)) {
      setBlocklist([...blocklist, blockInput]);
      setBlockInput('');
    }
  };
  const removeBlock = (site) => setBlocklist(blocklist.filter(b => b !== site));

  const addProc = () => {
    if (procInput && !processList.includes(procInput)) {
      setProcessList([...processList, procInput]);
      setProcInput('');
    }
  };
  const removeProc = (proc) => setProcessList(processList.filter(p => p !== proc));

  const applyBlocklist = async () => {
    await fetch('/api/devices/broadcast/block_websites', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ blocklist })
    });
    setSnackbarMsg('Blocklist applied to all devices!');
    setSnackbarOpen(true);
  };
  const applyProcList = async () => {
    await fetch('/api/devices/broadcast/block_processes', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ procList: processList })
    });
    setSnackbarMsg('Process list applied to all devices!');
    setSnackbarOpen(true);
  };

  return (
    <Box>
      <Typography variant="h4" sx={{ fontWeight: 700, mb: 2 }}>Settings</Typography>
      <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
        <Card sx={{ flex: 1 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>Website Blocklist</Typography>
            <Stack direction="row" spacing={1} sx={{ mb: 2 }}>
              <TextField label="Add website" size="small" value={blockInput} onChange={e => setBlockInput(e.target.value)} />
              <Button variant="contained" onClick={addBlock}>Add</Button>
            </Stack>
            <List>
              {blocklist.map(site => (
                <ListItem key={site} secondaryAction={
                  <IconButton edge="end" onClick={() => removeBlock(site)}><DeleteIcon /></IconButton>
                }>
                  <ListItemText primary={typeof site === 'object' ? site.name : site} />
                </ListItem>
              ))}
            </List>
            <Button variant="outlined" color="primary" sx={{ mt: 2 }} onClick={applyBlocklist}>Apply to All Devices</Button>
          </CardContent>
        </Card>
        <Card sx={{ flex: 1 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom>Restricted Processes</Typography>
            <Stack direction="row" spacing={1} sx={{ mb: 2 }}>
              <TextField label="Add process" size="small" value={procInput} onChange={e => setProcInput(e.target.value)} />
              <Button variant="contained" onClick={addProc}>Add</Button>
            </Stack>
            <List>
              {processList.map(proc => (
                <ListItem key={proc} secondaryAction={
                  <IconButton edge="end" onClick={() => removeProc(proc)}><DeleteIcon /></IconButton>
                }>
                  <ListItemText primary={typeof proc === 'object' ? proc.name : proc} />
                </ListItem>
              ))}
            </List>
            <Button variant="outlined" color="primary" sx={{ mt: 2 }} onClick={applyProcList}>Apply to All Devices</Button>
          </CardContent>
        </Card>
      </Stack>
      <Snackbar open={snackbarOpen} autoHideDuration={3000} onClose={() => setSnackbarOpen(false)}>
        <Alert onClose={() => setSnackbarOpen(false)} severity="success" sx={{ width: '100%' }}>
          {snackbarMsg}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default SettingsPage; 