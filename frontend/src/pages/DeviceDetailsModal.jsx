import React, { useState, useEffect } from 'react';
import { Box, Typography, Paper, Button, Divider, TextField, IconButton, Collapse, List, ListItem, ListItemText, ListItemSecondaryAction, Tooltip, MenuItem, Select, InputLabel, FormControl, Avatar } from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import BlockIcon from '@mui/icons-material/Block';
import Autocomplete from '@mui/material/Autocomplete';
import Dialog from '@mui/material/Dialog';
import DialogTitle from '@mui/material/DialogTitle';
import DialogContent from '@mui/material/DialogContent';
import DialogActions from '@mui/material/DialogActions';
import Snackbar from '@mui/material/Snackbar';
import Alert from '@mui/material/Alert';
import Card from '@mui/material/Card';
import CardContent from '@mui/material/CardContent';
import Divider from '@mui/material/Divider';
import Chip from '@mui/material/Chip';
import ComputerIcon from '@mui/icons-material/Computer';
import MemoryIcon from '@mui/icons-material/Memory';
import SpeedIcon from '@mui/icons-material/Speed';
import AccessTimeIcon from '@mui/icons-material/AccessTime';

function DeviceDetailsModal({ open, onClose, device, onLock, onBlock, onUpdateBlocklist, onUpdateProcList, onSendCommand }) {
  const [processesCollapsed, setProcessesCollapsed] = useState(true);
  const [processSearch, setProcessSearch] = useState('');
  const [localProcList, setLocalProcList] = useState([]);
  const [snackbarMsg, setSnackbarMsg] = useState('');
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [processFilter, setProcessFilter] = useState('all');
  const [confirmAction, setConfirmAction] = useState(null);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [showMsgDialog, setShowMsgDialog] = useState(false);
  const [customCmd, setCustomCmd] = useState('');
  const [cmdResult, setCmdResult] = useState('');
  const [logs, setLogs] = useState([]);
  const [blockInput, setBlockInput] = useState('');
  const [procInput, setProcInput] = useState('');

  useEffect(() => {
    setLocalProcList(device.procList || []);
  }, [device.procList]);

  useEffect(() => {
    if (device && device._id) {
      fetch(`/api/devices/${device._id}/logs`)
        .then(res => res.json())
        .then(setLogs)
        .catch(() => setLogs([]));
    }
  }, [device]);

  const filteredProcesses = (device.processes || [])
    .filter(proc => proc.toLowerCase().includes(processSearch.toLowerCase()))
    .filter(proc => {
      if (processFilter === 'all') return true;
      if (processFilter === 'blocked') return (localProcList || []).includes(proc);
      if (processFilter === 'running') return !(localProcList || []).includes(proc);
      return true;
    });

  // Command handlers
  const handleLock = () => setConfirmAction('lock');
  const handleShutdown = () => setConfirmAction('shutdown');
  const handleConfirm = () => {
    if (confirmAction === 'lock') onSendCommand(device, 'lock');
    if (confirmAction === 'shutdown') onSendCommand(device, 'shutdown');
    setConfirmAction(null);
    setConfirmOpen(false);
  };

  const handleRunCommand = async () => {
    if (!customCmd) return;
    await onSendCommand(device, 'run_command', { command: customCmd });
    setCmdResult('Command sent! Check logs for output.');
    setCustomCmd('');
  };

  const handleAddBlock = () => {
    if (blockInput.trim() && !device.blocklist.includes(blockInput.trim())) {
      onUpdateBlocklist(device, [...device.blocklist, blockInput.trim()]);
      setBlockInput('');
      setSnackbarMsg(`Domain '${blockInput.trim()}' added to block list.`);
      setSnackbarOpen(true);
    } else if (device.blocklist.includes(blockInput.trim())) {
      setSnackbarMsg(`Domain '${blockInput.trim()}' is already in the block list.`);
      setSnackbarOpen(true);
    } else {
      setSnackbarMsg('Please enter a valid domain.');
      setSnackbarOpen(true);
    }
  };

  const handleSaveBlocklist = () => {
    onUpdateBlocklist(device, device.blocklist);
    setSnackbarMsg('Blocklist saved.');
    setSnackbarOpen(true);
  };

  const handleAddProc = () => {
    if (procInput.trim() && !localProcList.includes(procInput.trim())) {
      onUpdateProcList(device, [...localProcList, procInput.trim()]);
      setProcInput('');
      setSnackbarMsg(`Process '${procInput.trim()}' added to restricted list.`);
      setSnackbarOpen(true);
    } else if (localProcList.includes(procInput.trim())) {
      setSnackbarMsg(`Process '${procInput.trim()}' is already in the restricted list.`);
      setSnackbarOpen(true);
    } else {
      setSnackbarMsg('Please enter a valid process name.');
      setSnackbarOpen(true);
    }
  };

  const handleSaveProcList = () => {
    onUpdateProcList(device, localProcList);
    setSnackbarMsg('Process list saved.');
    setSnackbarOpen(true);
  };

  return (
    <Box sx={{ mt: 1, p: 0 }}>
      <Card variant="outlined" sx={{ mb: 2 }}>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1 }}>
            <Avatar sx={{ bgcolor: device.isOnline ? 'primary.main' : 'grey.500', width: 48, height: 48 }}>
              <ComputerIcon />
            </Avatar>
            <Box>
              <Typography variant="h6" sx={{ fontWeight: 700 }}>{device.name}</Typography>
              <Typography variant="body2" color="text.secondary">{device.ip}</Typography>
            </Box>
            <Chip label={device.isOnline ? 'Online' : 'Offline'} color={device.isOnline ? 'success' : 'default'} size="small" sx={{ ml: 'auto' }} />
          </Box>
          <Box sx={{ display: 'flex', gap: 2, mb: 1 }}>
            <Chip icon={<SpeedIcon />} label={`CPU: ${device.cpu || '--'}%`} color={device.cpu > 80 ? 'error' : 'primary'} size="small" />
            <Chip icon={<MemoryIcon />} label={`Mem: ${device.memory || '--'}%`} color={device.memory > 80 ? 'error' : 'primary'} size="small" />
            <Chip icon={<AccessTimeIcon />} label={`Last seen: ${device.lastSeen ? new Date(device.lastSeen).toLocaleString() : 'never'}`} size="small" />
          </Box>
        </CardContent>
      </Card>
      <Divider sx={{ mb: 2 }} />
      {/* Processes Section */}
      <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1, display: 'flex', alignItems: 'center', cursor: 'pointer' }} onClick={() => setProcessesCollapsed(!processesCollapsed)}>
        Processes
        {processesCollapsed ? <ExpandMoreIcon sx={{ ml: 1 }} /> : <ExpandLessIcon sx={{ ml: 1 }} />}
      </Typography>
      <Collapse in={!processesCollapsed}>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center', mb: 1 }}>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Filter</InputLabel>
            <Select value={processFilter} label="Filter" onChange={e => setProcessFilter(e.target.value)}>
              <MenuItem value="all">All</MenuItem>
              <MenuItem value="running">Running</MenuItem>
              <MenuItem value="blocked">Blocked</MenuItem>
            </Select>
          </FormControl>
          <Autocomplete
            freeSolo
            options={Array.from(new Set(device.processes || []))}
            inputValue={processSearch}
            onInputChange={(_, newInputValue) => setProcessSearch(newInputValue)}
            renderInput={(params) => (
              <TextField {...params} size="small" placeholder="Search process..." fullWidth />
            )}
            sx={{ flex: 1 }}
          />
        </Box>
        <List dense>
          {filteredProcesses.map((proc, idx) => (
            <ListItem key={proc + idx} secondaryAction={
              <Box sx={{ display: 'flex', gap: 1 }}>
                <Tooltip title="Block process">
                  <IconButton edge="end" onClick={() => {
                    if (!localProcList.includes(proc)) {
                      setLocalProcList([...localProcList, proc]);
                      setSnackbarMsg(`Process '${proc}' added to block list.`);
                      setSnackbarOpen(true);
                    }
                  }}>
                    <BlockIcon />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Kill process">
                  <IconButton edge="end" onClick={() => onSendCommand(device, 'kill_process', { process: proc })}>
                    <DeleteIcon />
                  </IconButton>
                </Tooltip>
              </Box>
            }>
              <ListItemText primary={proc} />
            </ListItem>
          ))}
        </List>
      </Collapse>
      <Divider sx={{ my: 2 }} />
      {/* Blocklist Section */}
      <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>Blocked Websites</Typography>
      <Box sx={{ display: 'flex', gap: 1, mb: 1, flexWrap: 'wrap' }}>
        {(device.blocklist || []).map(domain => (
          <Chip key={domain} label={domain} onDelete={() => onUpdateBlocklist(device, (device.blocklist || []).filter(d => d !== domain))} sx={{ mb: 1 }} />
        ))}
        <TextField size="small" placeholder="Add domain" value={blockInput} onChange={e => setBlockInput(e.target.value)} sx={{ minWidth: 140 }} />
        <Button variant="contained" size="small" onClick={handleAddBlock} sx={{ minWidth: 80 }}>Add</Button>
      </Box>
      <Button onClick={handleSaveBlocklist} color="success" variant="contained" sx={{ mb: 2 }}>Save Blocklist</Button>
      <Divider sx={{ my: 2 }} />
      {/* Restricted Processes Section */}
      <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>Restricted Processes</Typography>
      <Box sx={{ display: 'flex', gap: 1, mb: 1, flexWrap: 'wrap' }}>
        {(localProcList || []).map(proc => (
          <Chip key={proc} label={proc} onDelete={() => setLocalProcList(localProcList.filter(p => p !== proc))} sx={{ mb: 1 }} />
        ))}
        <TextField size="small" placeholder="Add process" value={procInput} onChange={e => setProcInput(e.target.value)} sx={{ minWidth: 140 }} />
        <Button variant="contained" size="small" onClick={handleAddProc} sx={{ minWidth: 80 }}>Add</Button>
      </Box>
      <Button onClick={handleSaveProcList} color="success" variant="contained" sx={{ mb: 2 }}>Save Process List</Button>
      <Divider sx={{ my: 2 }} />
      {/* Logs Section */}
      <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>Device Logs</Typography>
      <Paper variant="outlined" sx={{ maxHeight: 200, overflow: 'auto', p: 1, mb: 2 }}>
        {logs.length === 0 ? (
          <Typography variant="body2" color="text.secondary">No logs available.</Typography>
        ) : (
          <List dense>
            {logs.map(log => (
              <ListItem key={log._id} sx={log.type === 'alert' ? { bgcolor: '#fff3e0' } : {}}>
                <ListItemText
                  primary={<>
                    <b>{log.type.charAt(0).toUpperCase() + log.type.slice(1)}</b>: {log.message}
                  </>}
                  secondary={new Date(log.timestamp).toLocaleString()}
                />
              </ListItem>
            ))}
          </List>
        )}
      </Paper>
      <Divider sx={{ my: 2 }} />
      {/* Run Command Section */}
      <Card variant="outlined" sx={{ mb: 2 }}>
        <CardContent>
          <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>Run Command</Typography>
          <TextField
            label="Shell Command"
            value={customCmd}
            onChange={e => setCustomCmd(e.target.value)}
            size="small"
            fullWidth
            disabled={!device.isOnline}
          />
          <Button
            variant="contained"
            sx={{ mt: 1 }}
            onClick={handleRunCommand}
            disabled={!device.isOnline || !customCmd}
          >
            Run
          </Button>
          {cmdResult && <Typography variant="body2" color="success.main" sx={{ mt: 1 }}>{cmdResult}</Typography>}
        </CardContent>
      </Card>
      <Divider sx={{ my: 2 }} />
      {/* Action Buttons */}
      <Box sx={{ display: 'flex', gap: 2, mb: 2, justifyContent: 'center' }}>
        <Tooltip title="Lock this PC" arrow>
          <span><Button variant="outlined" onClick={handleLock} disabled={!device.isOnline}>Lock</Button></span>
        </Tooltip>
        <Tooltip title="Shutdown this PC" arrow>
          <span><Button variant="contained" color="error" onClick={handleShutdown} disabled={!device.isOnline}>Shutdown</Button></span>
        </Tooltip>
        <Tooltip title="Show a message on this PC" arrow>
          <span><Button variant="contained" color="info" onClick={() => setShowMsgDialog(true)} disabled={!device.isOnline}>Show Message</Button></span>
        </Tooltip>
      </Box>
      <Dialog open={!!confirmAction} onClose={() => setConfirmAction(null)}>
        <DialogTitle>Confirm {confirmAction === 'lock' ? 'Lock' : 'Shutdown'}</DialogTitle>
        <DialogContent>
          <Typography>Are you sure you want to {confirmAction} {device?.name}?</Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmAction(null)}>Cancel</Button>
          <Button variant="contained" color={confirmAction === 'shutdown' ? 'error' : 'primary'} onClick={handleConfirm}>Yes, {confirmAction}</Button>
        </DialogActions>
      </Dialog>
      <Snackbar open={snackbarOpen} autoHideDuration={3000} onClose={() => setSnackbarOpen(false)}>
        <Alert onClose={() => setSnackbarOpen(false)} severity="success" sx={{ width: '100%' }}>
          {snackbarMsg}
        </Alert>
      </Snackbar>
    </Box>
  );
} 