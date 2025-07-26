import React, { useState, useEffect, useRef } from 'react';
import {
  AppBar, Toolbar, Typography, IconButton, Drawer, List, ListItem, ListItemIcon, ListItemText, Box, Grid, Card, CardContent, Chip, Button, Divider, Paper, List as MuiList, ListItem as MuiListItem, ListItemText as MuiListItemText, Dialog, DialogTitle, DialogContent, DialogActions, TextField, Snackbar, Alert, DialogContentText, Checkbox, FormControlLabel, InputAdornment, Switch, Select, MenuItem, Avatar, Tooltip, Popover, FormControl, InputLabel, TableContainer, Table, TableHead, TableRow, TableCell, TableBody, Paper as MuiPaper
} from '@mui/material';
import MenuIcon from '@mui/icons-material/Menu';
import DashboardIcon from '@mui/icons-material/Dashboard';
import ListAltIcon from '@mui/icons-material/ListAlt';
import SettingsIcon from '@mui/icons-material/Settings';
import ComputerIcon from '@mui/icons-material/Computer';
import WarningIcon from '@mui/icons-material/Warning';
import CampaignIcon from '@mui/icons-material/Campaign';
import LogoutIcon from '@mui/icons-material/Logout';
import DeleteIcon from '@mui/icons-material/Delete';
import SearchIcon from '@mui/icons-material/Search';
import SettingsSuggestIcon from '@mui/icons-material/SettingsSuggest';
import ChevronLeftIcon from '@mui/icons-material/ChevronLeft';
import MeetingRoomIcon from '@mui/icons-material/MeetingRoom';
import PowerOffIcon from '@mui/icons-material/PowerOff';
import Timeline from '@mui/lab/Timeline';
import TimelineItem from '@mui/lab/TimelineItem';
import TimelineSeparator from '@mui/lab/TimelineSeparator';
import TimelineConnector from '@mui/lab/TimelineConnector';
import TimelineContent from '@mui/lab/TimelineContent';
import TimelineDot from '@mui/lab/TimelineDot';
import { Routes, Route, useNavigate } from 'react-router-dom';
import LogsPage from './LogsPage';
import SettingsPage from './SettingsPage';
import MessageIcon from '@mui/icons-material/Message';
import PowerSettingsNewIcon from '@mui/icons-material/PowerSettingsNew';
import GroupWorkIcon from '@mui/icons-material/GroupWork';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import NotificationsIcon from '@mui/icons-material/Notifications';
import ScreenShareIcon from '@mui/icons-material/ScreenShare';
import StopScreenShareIcon from '@mui/icons-material/StopScreenShare';
import VisibilityIcon from '@mui/icons-material/Visibility';
import SecurityIcon from '@mui/icons-material/Security';
import TimerIcon from '@mui/icons-material/Timer';
import SchoolIcon from '@mui/icons-material/School';
import NetworkCheckIcon from '@mui/icons-material/NetworkCheck';
import SpeedIcon from '@mui/icons-material/Speed';
import DataUsageIcon from '@mui/icons-material/DataUsage';

// Remove mockLabs and mockAlerts, only use real data from backend

function DeviceDetailsModal({ open, onClose, device, onLock, onBlock, onUpdateBlocklist, onUpdateProcList, onSendCommand }) {
  const [blockInput, setBlockInput] = useState('');
  const [localBlocklist, setLocalBlocklist] = useState(device?.blocklist || []);
  const [procInput, setProcInput] = useState('');
  const [localProcList, setLocalProcList] = useState(device?.procList || []);
  const [logs, setLogs] = useState([]);
  const [showMsgDialog, setShowMsgDialog] = useState(false);
  const [customMsg, setCustomMsg] = useState('');

  useEffect(() => {
    setLocalBlocklist(device?.blocklist || []);
    setLocalProcList(device?.procList || []);
    if (device && device._id) {
      fetch(`/api/devices/${device._id}/logs`)
        .then(res => res.json())
        .then(setLogs)
        .catch(() => setLogs([]));
    }
  }, [device]);

  const handleAddBlock = () => {
    if (blockInput && !localBlocklist.includes(blockInput)) {
      setLocalBlocklist([...localBlocklist, blockInput]);
      setBlockInput('');
    }
  };
  const handleRemoveBlock = (domain) => {
    setLocalBlocklist(localBlocklist.filter(d => d !== domain));
  };
  const handleSaveBlocklist = () => {
    onUpdateBlocklist(device, localBlocklist);
  };

  const handleAddProc = () => {
    if (procInput && !localProcList.includes(procInput)) {
      setLocalProcList([...localProcList, procInput]);
      setProcInput('');
    }
  };
  const handleRemoveProc = (proc) => {
    setLocalProcList(localProcList.filter(p => p !== proc));
  };
  const handleSaveProcList = () => {
    onUpdateProcList(device, localProcList);
  };

  if (!device) return null;
  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Device Details - {device.name}</DialogTitle>
      <DialogContent dividers>
        <Typography variant="subtitle1">IP Address: {device.ip}</Typography>
        <Box sx={{ mt: 1, mb: 1 }}>
          <Chip label={device.isOnline ? 'On' : 'Offline'} color={device.isOnline ? 'primary' : 'default'} size="small" sx={{ mr: 1 }} />
          <Chip label={`CPU: ${device.cpu}%`} color={device.cpu > 80 ? 'error' : 'primary'} size="small" sx={{ mr: 1 }} />
          <Chip label={`Mem: ${device.memory}%`} color={device.memory > 80 ? 'error' : 'primary'} size="small" />
        </Box>
        <Typography variant="body2" sx={{ mt: 1, fontWeight: 500 }}>Processes:</Typography>
        <MuiList dense>
          {(device.processes || []).map((proc, idx) => (
            <MuiListItem key={idx}>
              <MuiListItemText primary={proc} />
            </MuiListItem>
          ))}
        </MuiList>
        <Divider sx={{ my: 2 }} />
        <Typography variant="h6" sx={{ mb: 1 }}>Blocked Domains (This PC)</Typography>
        <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
          <TextField label="Add domain" size="small" value={blockInput} onChange={e => setBlockInput(e.target.value)} />
          <Button variant="contained" onClick={handleAddBlock}>Add</Button>
        </Box>
        <MuiList dense>
          {(localBlocklist || []).map((domain, idx) => (
            <MuiListItem key={domain} secondaryAction={
              <IconButton edge="end" onClick={() => handleRemoveBlock(domain)}><DeleteIcon /></IconButton>
            }>
              <MuiListItemText primary={domain} />
            </MuiListItem>
          ))}
        </MuiList>
        <Button onClick={handleSaveBlocklist} color="success" variant="contained" sx={{ mt: 1, mb: 2 }}>Save Blocklist</Button>
        <Divider sx={{ my: 2 }} />
        <Typography variant="h6" sx={{ mb: 1 }}>Restricted Processes (This PC)</Typography>
        <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
          <TextField label="Add process" size="small" value={procInput} onChange={e => setProcInput(e.target.value)} />
          <Button variant="contained" onClick={handleAddProc}>Add</Button>
        </Box>
        <MuiList dense>
          {(localProcList || []).map((proc, idx) => (
            <MuiListItem key={proc} secondaryAction={
              <IconButton edge="end" onClick={() => handleRemoveProc(proc)}><DeleteIcon /></IconButton>
            }>
              <MuiListItemText primary={proc} />
            </MuiListItem>
          ))}
        </MuiList>
        <Button onClick={handleSaveProcList} color="success" variant="contained" sx={{ mt: 1 }}>Save Process List</Button>
        <Divider sx={{ my: 2 }} />
        <Typography variant="h6" sx={{ mb: 1 }}>Device History</Typography>
        {logs.length === 0 ? (
          <Typography variant="body2" color="text.secondary">No history available.</Typography>
        ) : (
          <Timeline position="right" sx={{ p: 0, mt: 1 }}>
            {logs.map(log => (
              <TimelineItem key={log._id}>
                <TimelineSeparator>
                  <TimelineDot color={log.type === 'status' ? 'primary' : log.type === 'command' ? 'secondary' : 'warning'} />
                  <TimelineConnector />
                </TimelineSeparator>
                <TimelineContent>
                  <Typography variant="body2">{log.message}</Typography>
                  <Typography variant="caption" color="text.secondary">{new Date(log.timestamp).toLocaleString()}</Typography>
                </TimelineContent>
              </TimelineItem>
            ))}
          </Timeline>
        )}
        <Divider sx={{ my: 2 }} />
        <Typography variant="h6" sx={{ mb: 1 }}>Remote Commands</Typography>
        <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
          <Tooltip title="Lock this PC" arrow>
            <span><Button variant="outlined" startIcon={<PowerOffIcon />} onClick={() => onSendCommand(device, 'lock')} disabled={!device.isOnline}>Lock</Button></span>
          </Tooltip>
          <Tooltip title="Shutdown this PC" arrow>
            <span><Button variant="contained" color="error" startIcon={<PowerSettingsNewIcon />} onClick={() => onSendCommand(device, 'shutdown')} disabled={!device.isOnline}>Shutdown</Button></span>
          </Tooltip>
          <Tooltip title="Show a message on this PC" arrow>
            <span><Button variant="contained" color="info" startIcon={<MessageIcon />} onClick={() => setShowMsgDialog(true)} disabled={!device.isOnline}>Show Message</Button></span>
          </Tooltip>
        </Box>
        <Dialog open={showMsgDialog} onClose={() => setShowMsgDialog(false)}>
          <DialogTitle>Send Message to {device?.name}</DialogTitle>
          <DialogContent>
            <TextField
              label="Message"
              value={customMsg}
              onChange={e => setCustomMsg(e.target.value)}
              fullWidth
              multiline
              minRows={2}
            />
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setShowMsgDialog(false)}>Cancel</Button>
            <Button variant="contained" onClick={() => { onSendCommand(device, 'show_message', { message: customMsg }); setShowMsgDialog(false); setCustomMsg(''); }}>Send</Button>
          </DialogActions>
        </Dialog>
      </DialogContent>
      <DialogActions>
        <Button variant="outlined" color="primary" onClick={() => onLock(device)}>Lock</Button>
        <Button variant="contained" color="warning" onClick={() => onBlock(device)}>Block Site</Button>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}

function BroadcastMessageModal({ open, onClose, onSend }) {
  const [message, setMessage] = useState('');
  const [command, setCommand] = useState('show_message');
  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Broadcast Command</DialogTitle>
      <DialogContent dividers>
        <TextField
          select
          label="Command"
          value={command}
          onChange={e => setCommand(e.target.value)}
          fullWidth
          sx={{ mb: 2 }}
        >
          <MenuItem value="show_message">Show Message</MenuItem>
          <MenuItem value="lock">Lock Screen</MenuItem>
          <MenuItem value="shutdown">Shutdown</MenuItem>
        </TextField>
        {command === 'show_message' && (
          <TextField
            label="Message to broadcast"
            multiline
            rows={4}
            fullWidth
            value={message}
            onChange={e => setMessage(e.target.value)}
          />
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button variant="contained" onClick={() => { onSend(command, message); setMessage(''); }}>Send</Button>
      </DialogActions>
    </Dialog>
  );
}

function ScreenSharingModal({ open, onClose, devices, onStartSharing, onStopSharing }) {
  const [sourceDevice, setSourceDevice] = useState('');
  const [targetDevices, setTargetDevices] = useState([]);
  const [sharingActive, setSharingActive] = useState(false);
  const [shareType, setShareType] = useState('instructor'); // 'instructor' or 'student'

  const handleStartSharing = () => {
    if (sourceDevice && targetDevices.length > 0) {
      onStartSharing(sourceDevice, targetDevices, shareType);
      setSharingActive(true);
    }
  };

  const handleStopSharing = () => {
    onStopSharing();
    setSharingActive(false);
    setSourceDevice('');
    setTargetDevices([]);
  };

  const onlineDevices = devices.filter(d => d.isOnline);

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <ScreenShareIcon />
          Screen Sharing & Demonstration Mode
        </Box>
      </DialogTitle>
      <DialogContent>
        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>Share Type</Typography>
          <Box sx={{ display: 'flex', gap: 2 }}>
            <FormControlLabel
              control={
                <Checkbox
                  checked={shareType === 'instructor'}
                  onChange={() => setShareType('instructor')}
                />
              }
              label="Instructor to Students (Share your screen with class)"
            />
            <FormControlLabel
              control={
                <Checkbox
                  checked={shareType === 'student'}
                  onChange={() => setShareType('student')}
                />
              }
              label="Student to Class (Share student screen with class)"
            />
          </Box>
        </Box>

        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            {shareType === 'instructor' ? 'Source Device (Your Screen)' : 'Source Device (Student Screen)'}
          </Typography>
          <FormControl fullWidth>
            <InputLabel>Select Source Device</InputLabel>
            <Select
              value={sourceDevice}
              onChange={(e) => setSourceDevice(e.target.value)}
              label="Select Source Device"
            >
              {onlineDevices.map(device => (
                <MenuItem key={device._id} value={device._id}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <ComputerIcon />
                    {device.name} ({device.ip})
                  </Box>
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Box>

        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>
            Target Devices (Viewers)
          </Typography>
          <Box sx={{ maxHeight: 200, overflow: 'auto', border: 1, borderColor: 'divider', borderRadius: 1, p: 1 }}>
            {onlineDevices.map(device => (
              <FormControlLabel
                key={device._id}
                control={
                  <Checkbox
                    checked={targetDevices.includes(device._id)}
                    onChange={(e) => {
                      if (e.target.checked) {
                        setTargetDevices([...targetDevices, device._id]);
                      } else {
                        setTargetDevices(targetDevices.filter(id => id !== device._id));
                      }
                    }}
                    disabled={device._id === sourceDevice}
                  />
                }
                label={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <ComputerIcon />
                    {device.name} ({device.ip})
                  </Box>
                }
              />
            ))}
          </Box>
        </Box>

        {sharingActive && (
          <Alert severity="info" sx={{ mb: 2 }}>
            Screen sharing is active. Students can view the shared screen on their devices.
          </Alert>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        {!sharingActive ? (
          <Button
            variant="contained"
            color="primary"
            startIcon={<ScreenShareIcon />}
            onClick={handleStartSharing}
            disabled={!sourceDevice || targetDevices.length === 0}
          >
            Start Sharing
          </Button>
        ) : (
          <Button
            variant="contained"
            color="error"
            startIcon={<StopScreenShareIcon />}
            onClick={handleStopSharing}
          >
            Stop Sharing
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
}

function DashboardMain({ devices, onDeviceClick, onLock, onBlock, selected, onSelect, onSelectAll, allSelected, labFilter, setLabFilter, search, setSearch, groupFilter, setGroupFilter, onAssignGroup }) {
  // Show all devices, but style offline ones differently
  const filteredDevices = devices.filter(d =>
    (labFilter ? d.lab === labFilter : true) &&
    (search ? (d.name.toLowerCase().includes(search.toLowerCase()) || d.ip.includes(search)) : true) &&
    (groupFilter ? d.group === groupFilter : true)
  );
  // In DashboardMain, filter devices to only show online ones
  const connectedDevices = filteredDevices.filter(d => d.isOnline);
  return (
    <Box sx={{ flex: 3 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', mb: 2, gap: 2, flexWrap: 'wrap' }}>
        <FormControlLabel
          control={<Checkbox checked={allSelected} onChange={onSelectAll} />}
          label="Select All"
        />
        {['Lab A', 'Lab B', 'Lab C'].map(lab => (
          <Tooltip key={lab} title={`Show only ${lab}`} arrow>
            <FormControlLabel
              control={
                <Checkbox
                  checked={labFilter === lab}
                  onChange={() => setLabFilter(labFilter === lab ? '' : lab)}
                  sx={{ color: lab === 'Lab A' ? 'primary.main' : lab === 'Lab B' ? 'success.main' : 'warning.main' }}
                />
              }
              label={<Chip icon={<MeetingRoomIcon />} label={lab} color={lab === 'Lab A' ? 'primary' : lab === 'Lab B' ? 'success' : 'warning'} />}
            />
          </Tooltip>
        ))}
        <TextField
          size="small"
          placeholder="Search by name or IP"
          value={search}
          onChange={e => setSearch(e.target.value)}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon />
              </InputAdornment>
            ),
          }}
          sx={{ ml: 2, width: 220 }}
        />
        <TextField select label="Group" value={groupFilter} onChange={e => setGroupFilter(e.target.value)} size="small" sx={{ minWidth: 120, ml: 2 }}>
          <MenuItem value="">All Groups</MenuItem>
          {devices.map(d => d.group).filter((group, index, self) => self.indexOf(group) === index).map(group => <MenuItem key={group} value={group}>{group}</MenuItem>)}
        </TextField>
      </Box>
      {connectedDevices.length === 0 ? (
        <Box sx={{ textAlign: 'center', mt: 8, color: 'text.secondary' }}>
          <Typography variant="h6">No connected devices</Typography>
          <Typography variant="body2">All devices are offline or disconnected.</Typography>
        </Box>
      ) : (
        <Grid container spacing={4} justifyContent="center" alignItems="stretch">
          {connectedDevices.map(device => (
            <Grid item xs={12} sm={6} md={4} lg={3} key={device._id} sx={{ display: 'flex', justifyContent: 'center' }}>
              <Box sx={{ position: 'relative', width: 320 }}>
                <Card
                  sx={{
                    width: 320,
                    minHeight: 320,
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between',
                    alignItems: 'stretch',
                    bgcolor: device.isOnline ? 'rgba(33, 150, 243, 0.08)' : 'rgba(180, 180, 180, 0.10)',
                    borderLeft: `6px solid ${device.isOnline ? '#1976d2' : '#d32f2f'}`,
                    borderRadius: 3,
                    boxShadow: 4,
                    cursor: device.isOnline ? 'pointer' : 'not-allowed',
                    position: 'relative',
                    opacity: device.isOnline ? 1 : 0.7,
                    transition: 'transform 0.18s, box-shadow 0.18s, background 0.18s',
                    '&:hover': device.isOnline ? {
                      transform: 'translateY(-6px) scale(1.04)',
                      boxShadow: 10,
                      bgcolor: 'rgba(33, 150, 243, 0.16)',
                    } : {},
                    p: 2,
                  }}
                  onClick={() => device.isOnline && onDeviceClick(device)}
                  tabIndex={0}
                  aria-label={`Open details for ${device.name}`}
                  onKeyDown={e => { if (e.key === 'Enter' && device.isOnline) onDeviceClick(device); }}
                >
                  <Checkbox
                    checked={selected.includes(device._id)}
                    onClick={e => { e.stopPropagation(); onSelect(device._id); }}
                    sx={{ position: 'absolute', top: 8, left: 8, zIndex: 2 }}
                    inputProps={{ 'aria-label': `Select ${device.name}` }}
                    disabled={!device.isOnline}
                  />
                  <CardContent sx={{ pt: 4, pb: 2, flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 1, gap: 1 }}>
                      <Avatar sx={{ bgcolor: device.isOnline ? 'primary.main' : 'grey.500', width: 40, height: 40 }}>
                        <ComputerIcon />
                      </Avatar>
                      <Typography variant="h6" sx={{ fontWeight: 700 }}>{device.name}</Typography>
                    </Box>
                    <Typography variant="body2" color="text.secondary">{device.ip}</Typography>
                    <Chip icon={<MeetingRoomIcon />} label={device.lab} size="small" color={device.lab === 'Lab A' ? 'primary' : device.lab === 'Lab B' ? 'success' : 'warning'} sx={{ mt: 1, mb: 1 }} />
                    <Box sx={{ mt: 1, mb: 1, display: 'flex', gap: 1, flexWrap: 'wrap', justifyContent: 'center' }}>
                      <Chip label={device.isOnline ? 'On' : 'Offline'} color={device.isOnline ? 'primary' : 'default'} size="small" />
                      <Chip label={`CPU: ${device.cpu || '--'}%`} color={device.cpu > 80 ? 'error' : 'primary'} size="small" />
                      <Chip label={`Mem: ${device.memory || '--'}%`} color={device.memory > 80 ? 'error' : 'primary'} size="small" />
                    </Box>
                    {!device.isOnline && (
                      <Box sx={{ mt: 2, mb: 1, display: 'flex', alignItems: 'center', color: 'error.main', width: '100%', justifyContent: 'center' }}>
                        <PowerOffIcon sx={{ mr: 1 }} />
                        <Typography variant="body2" fontWeight={600}>Offline</Typography>
                      </Box>
                    )}
                    {!device.isOnline && device.lastSeen && (
                      <Typography variant="caption" color="text.secondary" sx={{ mb: 1 }}>
                        Last seen: {new Date(device.lastSeen).toLocaleString()}
                      </Typography>
                    )}
                  </CardContent>
                  <Box sx={{ mt: 2, display: 'flex', gap: 1, justifyContent: 'center', pb: 2 }}>
                    <Tooltip title={device.isOnline ? "Lock this PC" : "Device is offline. Actions disabled."} arrow>
                      <span><Button variant="outlined" size="small" onClick={e => { e.stopPropagation(); onLock(device); }} disabled={!device.isOnline}>Lock</Button></span>
                    </Tooltip>
                    <Tooltip title={device.isOnline ? "Block a site on this PC" : "Device is offline. Actions disabled."} arrow>
                      <span><Button variant="contained" size="small" color="warning" onClick={e => { e.stopPropagation(); onBlock(device); }} disabled={!device.isOnline}>Block Site</Button></span>
                    </Tooltip>
                    <Tooltip title={device.isOnline ? "Start Screen Sharing" : "Device is offline. Actions disabled."} arrow>
                      <span><Button variant="outlined" size="small" onClick={e => { e.stopPropagation(); onStartScreenSharing(device._id, devices.filter(d => d.isOnline).map(d => d._id), 'instructor'); }} disabled={!device.isOnline}>Screen Share</Button></span>
                    </Tooltip>
                  </Box>
                </Card>
                {!device.isOnline && (
                  <Box sx={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    height: '100%',
                    bgcolor: 'rgba(255,255,255,0.6)',
                    borderRadius: 3,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    pointerEvents: 'none',
                  }}>
                    <PowerOffIcon sx={{ fontSize: 48, color: 'error.main', mb: 1 }} />
                    <Typography variant="subtitle1" color="error" fontWeight={700}>Offline</Typography>
                  </Box>
                )}
              </Box>
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
}

function AlertsConfigModal({ open, onClose, alertSettings, onSave }) {
  const [cpuThreshold, setCpuThreshold] = useState(alertSettings.cpuThreshold || 90);
  const [restrictedProcess, setRestrictedProcess] = useState(alertSettings.restrictedProcess || 'chrome.exe');

  useEffect(() => {
    setCpuThreshold(alertSettings.cpuThreshold || 90);
    setRestrictedProcess(alertSettings.restrictedProcess || 'chrome.exe');
  }, [alertSettings]);

  const handleSave = () => {
    onSave({ cpuThreshold, restrictedProcess });
    onClose();
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="xs" fullWidth>
      <DialogTitle>Alert Settings</DialogTitle>
      <DialogContent dividers>
        <TextField
          label="CPU Alert Threshold (%)"
          type="number"
          value={cpuThreshold}
          onChange={e => setCpuThreshold(Number(e.target.value))}
          fullWidth
          sx={{ mb: 2 }}
          inputProps={{ min: 1, max: 100 }}
        />
        <TextField
          label="Restricted Process Alert"
          value={restrictedProcess}
          onChange={e => setRestrictedProcess(e.target.value)}
          fullWidth
        />
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        <Button variant="contained" onClick={handleSave}>Save</Button>
      </DialogActions>
    </Dialog>
  );
}

function friendlyTimeAgo(dateString) {
  if (!dateString) return 'never';
  const now = Date.now();
  const then = new Date(dateString).getTime();
  const diff = Math.floor((now - then) / 1000);
  if (diff < 10) return 'just now';
  if (diff < 60) return `${diff} seconds ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
  return new Date(dateString).toLocaleString();
}

function ExamModeModal({ open, onClose, devices, onStartExam, onStopExam, examActive }) {
  const [examSettings, setExamSettings] = useState({
    duration: 120, // minutes
    blockInternet: true,
    blockUSB: true,
    blockPrinting: true,
    disableTaskManager: true,
    disableAltTab: true,
    lockScreens: true,
    monitorActivity: true,
    allowedApps: ['notepad.exe', 'wordpad.exe'],
    allowedWebsites: [],
    examMessage: 'Exam in progress. Please do not attempt to access unauthorized resources.'
  });
  const [selectedDevices, setSelectedDevices] = useState([]);
  const [examName, setExamName] = useState('');

  const handleStartExam = () => {
    if (examName.trim() && selectedDevices.length > 0) {
      onStartExam(examName, selectedDevices, examSettings);
    }
  };

  const handleStopExam = () => {
    onStopExam();
  };

  const onlineDevices = devices.filter(d => d.isOnline);

  return (
    <Dialog open={open} onClose={onClose} maxWidth="lg" fullWidth>
      <DialogTitle>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <SecurityIcon />
          Exam Mode Configuration
        </Box>
      </DialogTitle>
      <DialogContent>
        {!examActive ? (
          <>
            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Exam Details</Typography>
              <TextField
                label="Exam Name"
                value={examName}
                onChange={(e) => setExamName(e.target.value)}
                fullWidth
                sx={{ mb: 2 }}
                placeholder="e.g., Computer Science Final Exam"
              />
              <TextField
                label="Duration (minutes)"
                type="number"
                value={examSettings.duration}
                onChange={(e) => setExamSettings({...examSettings, duration: parseInt(e.target.value) || 120})}
                sx={{ width: 200 }}
              />
            </Box>

            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Security Settings</Typography>
              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={examSettings.blockInternet}
                        onChange={(e) => setExamSettings({...examSettings, blockInternet: e.target.checked})}
                      />
                    }
                    label="Block Internet Access"
                  />
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={examSettings.blockUSB}
                        onChange={(e) => setExamSettings({...examSettings, blockUSB: e.target.checked})}
                      />
                    }
                    label="Block USB Devices"
                  />
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={examSettings.blockPrinting}
                        onChange={(e) => setExamSettings({...examSettings, blockPrinting: e.target.checked})}
                      />
                    }
                    label="Block Printing"
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={examSettings.disableTaskManager}
                        onChange={(e) => setExamSettings({...examSettings, disableTaskManager: e.target.checked})}
                      />
                    }
                    label="Disable Task Manager"
                  />
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={examSettings.disableAltTab}
                        onChange={(e) => setExamSettings({...examSettings, disableAltTab: e.target.checked})}
                      />
                    }
                    label="Disable Alt+Tab"
                  />
                  <FormControlLabel
                    control={
                      <Checkbox
                        checked={examSettings.lockScreens}
                        onChange={(e) => setExamSettings({...examSettings, lockScreens: e.target.checked})}
                      />
                    }
                    label="Lock Screens"
                  />
                </Grid>
              </Grid>
            </Box>

            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Allowed Applications</Typography>
              <TextField
                label="Allowed Applications (comma-separated)"
                value={examSettings.allowedApps.join(', ')}
                onChange={(e) => setExamSettings({...examSettings, allowedApps: e.target.value.split(',').map(s => s.trim()).filter(s => s)})}
                fullWidth
                placeholder="notepad.exe, wordpad.exe, calc.exe"
              />
            </Box>

            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Exam Message</Typography>
              <TextField
                label="Message to display on screens"
                value={examSettings.examMessage}
                onChange={(e) => setExamSettings({...examSettings, examMessage: e.target.value})}
                fullWidth
                multiline
                rows={3}
              />
            </Box>

            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Target Devices</Typography>
              <Box sx={{ maxHeight: 200, overflow: 'auto', border: 1, borderColor: 'divider', borderRadius: 1, p: 1 }}>
                {onlineDevices.map(device => (
                  <FormControlLabel
                    key={device._id}
                    control={
                      <Checkbox
                        checked={selectedDevices.includes(device._id)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedDevices([...selectedDevices, device._id]);
                          } else {
                            setSelectedDevices(selectedDevices.filter(id => id !== device._id));
                          }
                        }}
                      />
                    }
                    label={
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <ComputerIcon />
                        {device.name} ({device.ip})
                      </Box>
                    }
                  />
                ))}
              </Box>
            </Box>
          </>
        ) : (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <SecurityIcon sx={{ fontSize: 64, color: 'warning.main', mb: 2 }} />
            <Typography variant="h5" sx={{ mb: 2 }}>Exam Mode Active</Typography>
            <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
              Enhanced security measures are currently active on all selected devices.
            </Typography>
            <Alert severity="warning" sx={{ mb: 2 }}>
              All unauthorized activities are being monitored and logged.
            </Alert>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancel</Button>
        {!examActive ? (
          <Button
            variant="contained"
            color="warning"
            startIcon={<SecurityIcon />}
            onClick={handleStartExam}
            disabled={!examName.trim() || selectedDevices.length === 0}
          >
            Start Exam Mode
          </Button>
        ) : (
          <Button
            variant="contained"
            color="error"
            startIcon={<SecurityIcon />}
            onClick={handleStopExam}
          >
            Stop Exam Mode
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
}

function NetworkMonitoringModal({ open, onClose, devices }) {
  const [networkData, setNetworkData] = useState({});
  const [selectedDevice, setSelectedDevice] = useState('');
  const [timeRange, setTimeRange] = useState('1h'); // 1h, 6h, 24h

  useEffect(() => {
    if (open && devices.length > 0) {
      setSelectedDevice(devices[0]._id);
      fetchNetworkData(devices[0]._id, timeRange);
    }
  }, [open, devices, timeRange]);

  const fetchNetworkData = async (deviceId, range) => {
    try {
      const res = await fetch(`/api/devices/${deviceId}/network-stats?range=${range}`);
      const data = await res.json();
      setNetworkData(data);
    } catch (err) {
      console.error('Failed to fetch network data:', err);
    }
  };

  const handleDeviceChange = (deviceId) => {
    setSelectedDevice(deviceId);
    fetchNetworkData(deviceId, timeRange);
  };

  const onlineDevices = devices.filter(d => d.isOnline);

  return (
    <Dialog open={open} onClose={onClose} maxWidth="lg" fullWidth>
      <DialogTitle>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <NetworkCheckIcon />
          Network Monitoring
        </Box>
      </DialogTitle>
      <DialogContent>
        <Box sx={{ mb: 3 }}>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>Select Device</InputLabel>
                <Select
                  value={selectedDevice}
                  onChange={(e) => handleDeviceChange(e.target.value)}
                  label="Select Device"
                >
                  {onlineDevices.map(device => (
                    <MenuItem key={device._id} value={device._id}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <ComputerIcon />
                        {device.name} ({device.ip})
                      </Box>
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>Time Range</InputLabel>
                <Select
                  value={timeRange}
                  onChange={(e) => setTimeRange(e.target.value)}
                  label="Time Range"
                >
                  <MenuItem value="1h">Last Hour</MenuItem>
                  <MenuItem value="6h">Last 6 Hours</MenuItem>
                  <MenuItem value="24h">Last 24 Hours</MenuItem>
                </Select>
              </FormControl>
            </Grid>
          </Grid>
        </Box>

        {networkData && Object.keys(networkData).length > 0 ? (
          <>
            <Grid container spacing={3} sx={{ mb: 3 }}>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <SpeedIcon color="primary" />
                      <Typography variant="h6">Download Speed</Typography>
                    </Box>
                    <Typography variant="h4" color="primary">
                      {networkData.downloadSpeed || '0'} Mbps
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <SpeedIcon color="secondary" />
                      <Typography variant="h6">Upload Speed</Typography>
                    </Box>
                    <Typography variant="h4" color="secondary">
                      {networkData.uploadSpeed || '0'} Mbps
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <DataUsageIcon color="success" />
                      <Typography variant="h6">Data Used</Typography>
                    </Box>
                    <Typography variant="h4" color="success.main">
                      {networkData.dataUsed || '0'} GB
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={3}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <NetworkCheckIcon color="warning" />
                      <Typography variant="h6">Latency</Typography>
                    </Box>
                    <Typography variant="h4" color="warning.main">
                      {networkData.latency || '0'} ms
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>

            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Network Usage History</Typography>
              <Paper variant="outlined" sx={{ p: 2, height: 300, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Typography color="text.secondary">
                  Network usage chart would be displayed here
                </Typography>
              </Paper>
            </Box>

            <Box sx={{ mb: 3 }}>
              <Typography variant="h6" sx={{ mb: 2 }}>Active Connections</Typography>
              <TableContainer component={Paper} variant="outlined">
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Protocol</TableCell>
                      <TableCell>Local Address</TableCell>
                      <TableCell>Remote Address</TableCell>
                      <TableCell>Status</TableCell>
                      <TableCell>Data Transferred</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {(networkData.connections || []).map((conn, idx) => (
                      <TableRow key={idx}>
                        <TableCell>{conn.protocol}</TableCell>
                        <TableCell>{conn.localAddress}</TableCell>
                        <TableCell>{conn.remoteAddress}</TableCell>
                        <TableCell>
                          <Chip 
                            label={conn.status} 
                            color={conn.status === 'ESTABLISHED' ? 'success' : 'default'}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{conn.dataTransferred}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </TableContainer>
            </Box>

            <Box>
              <Typography variant="h6" sx={{ mb: 2 }}>Network Alerts</Typography>
              <List>
                {(networkData.alerts || []).map((alert, idx) => (
                  <ListItem key={idx}>
                    <ListItemIcon>
                      <WarningIcon color="warning" />
                    </ListItemIcon>
                    <ListItemText
                      primary={alert.message}
                      secondary={new Date(alert.timestamp).toLocaleString()}
                    />
                  </ListItem>
                ))}
              </List>
            </Box>
          </>
        ) : (
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <NetworkCheckIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
            <Typography variant="h6" color="text.secondary">
              No network data available
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Select a device to view network statistics
            </Typography>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
}

function DashboardShell({ onLogout, role, onRoleChange, mode, onModeToggle }) {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerCollapsed, setDrawerCollapsed] = useState(false);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [broadcastOpen, setBroadcastOpen] = useState(false);
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMsg, setSnackbarMsg] = useState('');
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [confirmAction, setConfirmAction] = useState(null);
  const [confirmDevice, setConfirmDevice] = useState(null);
  const [devices, setDevices] = useState([]);
  const navigate = useNavigate();
  const [selected, setSelected] = useState([]);
  const [labFilter, setLabFilter] = useState('');
  const [search, setSearch] = useState('');
  const [alertsConfigOpen, setAlertsConfigOpen] = useState(false);
  const [alertSettings, setAlertSettings] = useState({ cpuThreshold: 90, restrictedProcess: 'chrome.exe' });
  const [lastAlertId, setLastAlertId] = useState(null);
  const seenAlertIds = useRef(new Set());
  const [groups, setGroups] = useState([]);
  const [groupFilter, setGroupFilter] = useState('');
  const [activityAnchorEl, setActivityAnchorEl] = useState(null);
  const [activityLogs, setActivityLogs] = useState([]);
  const [activityDevice, setActivityDevice] = useState(null);
  const [alertCenterAnchorEl, setAlertCenterAnchorEl] = useState(null);
  const [alertLogs, setAlertLogs] = useState([]);
  const [readAlertIds, setReadAlertIds] = useState([]);
  const [alertSearch, setAlertSearch] = useState('');
  const [alertDeviceFilter, setAlertDeviceFilter] = useState('');
  const [screenSharingOpen, setScreenSharingOpen] = useState(false);
  const [activeSharing, setActiveSharing] = useState(null);
  const [examModeOpen, setExamModeOpen] = useState(false);
  const [examModeActive, setExamModeActive] = useState(false);
  const [networkMonitoringOpen, setNetworkMonitoringOpen] = useState(false);

  // Fetch groups
  useEffect(() => {
    async function fetchGroups() {
      try {
        const res = await fetch('/api/devices/groups');
        const data = await res.json();
        setGroups(data);
      } catch {}
    }
    fetchGroups();
  }, []);

  useEffect(() => {
    async function fetchDevices() {
      try {
        const res = await fetch('http://localhost:4000/api/devices');
        let data = await res.json();
        const now = Date.now();
        data = data.map(d => ({
          ...d,
          isOnline: d.status === 'On' && d.lastSeen && (now - new Date(d.lastSeen).getTime() < 30000)
        }));
        setDevices(data);
      } catch (err) {
        console.error('Failed to fetch devices:', err);
      }
    }
    fetchDevices();
    const interval = setInterval(fetchDevices, 3000); // was 10000 (10s), now 3s
    return () => clearInterval(interval);
  }, []);

  // Poll for new logs/alerts
  useEffect(() => {
    async function pollAlerts() {
      try {
        const res = await fetch('/api/devices');
        const devices = await res.json();
        for (const device of devices) {
          const logsRes = await fetch(`/api/devices/${device._id}/logs`);
          const logs = await logsRes.json();
          for (const log of logs) {
            if (log.type === 'alert' && !seenAlertIds.current.has(log._id)) {
              setSnackbarMsg(`ALERT: ${device.name}: ${log.message}`);
              setSnackbarOpen(true);
              seenAlertIds.current.add(log._id);
              break;
            }
          }
        }
      } catch (err) {
        // Ignore errors
      }
    }
    pollAlerts();
    const interval = setInterval(pollAlerts, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    async function fetchAlertLogs() {
      const res = await fetch('/api/logs?type=alert');
      const data = await res.json();
      setAlertLogs(data);
    }
    fetchAlertLogs();
    const interval = setInterval(fetchAlertLogs, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleBroadcastSend = async (command, msg) => {
    setBroadcastOpen(false);
    try {
      let params = {};
      if (command === 'show_message') params.message = msg;
      await fetch('/api/devices/broadcast', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command, params })
      });
      setSnackbarMsg('Broadcast sent!');
      setSnackbarOpen(true);
    } catch (err) {
      setSnackbarMsg('Failed to send broadcast');
      setSnackbarOpen(true);
    }
  };

  const handleLock = (device) => {
    setConfirmDevice(device);
    setConfirmAction('lock');
    setConfirmOpen(true);
  };
  const handleBlock = (device) => {
    setConfirmDevice(device);
    setConfirmAction('block');
    setConfirmOpen(true);
  };
  const handleConfirm = () => {
    setConfirmOpen(false);
    if (confirmAction === 'lock') {
      setSnackbarMsg(`Locked ${confirmDevice.name}`);
    } else if (confirmAction === 'block') {
      setSnackbarMsg(`Blocked site on ${confirmDevice.name}`);
    }
    setSnackbarOpen(true);
  };

  const handleUpdateBlocklist = (device, newBlocklist) => {
    setDevices(devices => devices.map(d => d._id === device._id ? { ...d, blocklist: newBlocklist } : d));
    setSnackbarMsg(`Blocklist updated for ${device.name}`);
    setSnackbarOpen(true);
    setSelectedDevice(null);
  };
  const handleUpdateProcList = (device, newProcList) => {
    setDevices(devices => devices.map(d => d._id === device._id ? { ...d, procList: newProcList } : d));
    setSnackbarMsg(`Process list updated for ${device.name}`);
    setSnackbarOpen(true);
    setSelectedDevice(null);
  };

  const handleSelect = (id) => {
    setSelected(selected => selected.includes(id) ? selected.filter(sid => sid !== id) : [...selected, id]);
  };
  const handleSelectAll = () => {
    const filtered = devices.filter(d =>
      (labFilter ? d.lab === labFilter : true) &&
      (search ? (d.name.toLowerCase().includes(search.toLowerCase()) || d.ip.includes(search)) : true) &&
      (groupFilter ? d.group === groupFilter : true)
    ).map(d => d._id);
    if (selected.length === filtered.length) {
      setSelected([]);
    } else {
      setSelected(filtered);
    }
  };
  const allSelected = (() => {
    const filtered = devices.filter(d =>
      (labFilter ? d.lab === labFilter : true) &&
      (search ? (d.name.toLowerCase().includes(search.toLowerCase()) || d.ip.includes(search)) : true) &&
      (groupFilter ? d.group === groupFilter : true)
    ).map(d => d._id);
    return filtered.length > 0 && filtered.every(id => selected.includes(id));
  })();

  // Bulk actions
  const handleBulkLock = () => {
    setSnackbarMsg(`Locked ${selected.length} PCs`);
    setSnackbarOpen(true);
    setSelected([]);
  };
  const handleBulkBlock = () => {
    setSnackbarMsg(`Blocked site on ${selected.length} PCs`);
    setSnackbarOpen(true);
    setSelected([]);
  };
  const handleBulkBroadcast = () => {
    setSnackbarMsg(`Broadcast sent to ${selected.length} PCs`);
    setSnackbarOpen(true);
    setSelected([]);
  };

  const onSendCommand = async (device, command, params) => {
    try {
      await fetch(`/api/devices/${device._id}/command`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command, params })
      });
      setSnackbarMsg(`Command sent: ${command}`);
      setSnackbarOpen(true);
    } catch (err) {
      setSnackbarMsg('Failed to send command');
      setSnackbarOpen(true);
    }
  };

  const onAssignGroup = async (device, group) => {
    await fetch(`/api/devices/${device._id}/group`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ group })
    });
    setSnackbarMsg(`Assigned ${device.name} to group: ${group || 'None'}`);
    setSnackbarOpen(true);
    // Optionally, refetch devices
  };

  const handleExportDevices = () => {
    window.open('/api/devices/export', '_blank');
  };

  const handleStartScreenSharing = async (sourceDeviceId, targetDeviceIds, shareType) => {
    try {
      await fetch('/api/devices/screen-sharing/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sourceDeviceId,
          targetDeviceIds,
          shareType
        })
      });
      setActiveSharing({ sourceDeviceId, targetDeviceIds, shareType });
      setSnackbarMsg('Screen sharing started successfully!');
      setSnackbarOpen(true);
    } catch (err) {
      setSnackbarMsg('Failed to start screen sharing');
      setSnackbarOpen(true);
    }
  };

  const handleStopScreenSharing = async () => {
    try {
      await fetch('/api/devices/screen-sharing/stop', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      setActiveSharing(null);
      setSnackbarMsg('Screen sharing stopped');
      setSnackbarOpen(true);
    } catch (err) {
      setSnackbarMsg('Failed to stop screen sharing');
      setSnackbarOpen(true);
    }
  };

  const handleStartExamMode = async (examName, deviceIds, settings) => {
    try {
      await fetch('/api/devices/exam-mode/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          examName,
          deviceIds,
          settings
        })
      });
      setExamModeActive(true);
      setSnackbarMsg(`Exam mode started: ${examName}`);
      setSnackbarOpen(true);
      setExamModeOpen(false);
    } catch (err) {
      setSnackbarMsg('Failed to start exam mode');
      setSnackbarOpen(true);
    }
  };

  const handleStopExamMode = async () => {
    try {
      await fetch('/api/devices/exam-mode/stop', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      setExamModeActive(false);
      setSnackbarMsg('Exam mode stopped');
      setSnackbarOpen(true);
      setExamModeOpen(false);
    } catch (err) {
      setSnackbarMsg('Failed to stop exam mode');
      setSnackbarOpen(true);
    }
  };

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: 'background.default' }}>
      <AppBar position="fixed">
        <Toolbar>
          <IconButton color="inherit" edge="start" onClick={() => setDrawerOpen(true)} sx={{ mr: 2 }} aria-label="Open navigation menu">
            <MenuIcon />
          </IconButton>
          <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1, fontWeight: 700, letterSpacing: 1 }}>
            <Avatar sx={{ bgcolor: 'primary.main', width: 32, height: 32, mr: 1 }}><ComputerIcon /></Avatar> LabMonitor
          </Typography>
          <FormControlLabel
            control={<Switch checked={mode === 'dark'} onChange={onModeToggle} inputProps={{ 'aria-label': 'Toggle dark mode' }} />}
            label={mode === 'dark' ? 'Dark' : 'Light'}
            sx={{ mr: 2 }}
          />
          <FormControlLabel
            control={
              <Select
                value={role}
                onChange={e => onRoleChange(e.target.value)}
                size="small"
                inputProps={{ 'aria-label': 'User role' }}
                sx={{ color: 'inherit', minWidth: 120 }}
              >
                <MenuItem value="admin">Admin</MenuItem>
                <MenuItem value="assistant">Lab Assistant</MenuItem>
              </Select>
            }
            label="Role"
            sx={{ mr: 2 }}
          />
          {role === 'admin' && (
            <Button color="inherit" startIcon={<SettingsSuggestIcon />} onClick={() => setAlertsConfigOpen(true)} aria-label="Configure alerts">
              Alerts Config
            </Button>
          )}
          <Button 
            color="inherit" 
            startIcon={<SecurityIcon />} 
            onClick={() => setExamModeOpen(true)}
            sx={{ 
              bgcolor: examModeActive ? 'error.main' : 'transparent',
              '&:hover': { bgcolor: examModeActive ? 'error.dark' : 'rgba(255,255,255,0.1)' }
            }}
            aria-label="Exam Mode"
          >
            {examModeActive ? 'Exam Active' : 'Exam Mode'}
          </Button>
          <Button color="inherit" startIcon={<ScreenShareIcon />} onClick={() => setScreenSharingOpen(true)} aria-label="Screen Sharing">
            Screen Share
          </Button>
          <Button color="inherit" startIcon={<CampaignIcon />} onClick={() => setBroadcastOpen(true)} aria-label="Broadcast message">
            Broadcast
          </Button>
          <Button color="inherit" startIcon={<NetworkCheckIcon />} onClick={() => setNetworkMonitoringOpen(true)} aria-label="Network Monitoring">
            Network
          </Button>
          <IconButton color="inherit" onClick={e => setAlertCenterAnchorEl(e.currentTarget)}>
            <NotificationsIcon />
            {alertLogs.filter(a => !readAlertIds.includes(a._id)).length > 0 && (
              <Box component="span" sx={{ bgcolor: 'error.main', color: 'white', borderRadius: '50%', px: 1, ml: 0.5, fontSize: 12 }}>{alertLogs.filter(a => !readAlertIds.includes(a._id)).length}</Box>
            )}
          </IconButton>
          <Button color="inherit" startIcon={<LogoutIcon />} onClick={onLogout} sx={{ ml: 2 }} aria-label="Logout">
            Logout
          </Button>
        </Toolbar>
      </AppBar>
      <Drawer anchor="left" open={drawerOpen} onClose={() => setDrawerOpen(false)} variant={drawerCollapsed ? 'persistent' : 'temporary'} sx={{ width: drawerCollapsed ? 72 : 240 }}>
        <Box sx={{ width: drawerCollapsed ? 72 : 240, display: 'flex', flexDirection: 'column', height: '100%' }}>
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', p: 1 }}>
            <Tooltip title={drawerCollapsed ? 'Expand menu' : 'Collapse menu'} arrow>
              <IconButton onClick={() => setDrawerCollapsed(c => !c)}>
                <ChevronLeftIcon sx={{ transform: drawerCollapsed ? 'rotate(180deg)' : 'none' }} />
              </IconButton>
            </Tooltip>
          </Box>
          <List>
            <ListItem button key="Dashboard" onClick={() => navigate('/dashboard')} aria-label="Dashboard">
              <ListItemIcon><DashboardIcon /></ListItemIcon>
              <ListItemText primary="Dashboard" />
            </ListItem>
            <ListItem button key="Logs" onClick={() => navigate('/dashboard/logs')} aria-label="Logs">
              <ListItemIcon><ListAltIcon /></ListItemIcon>
              <ListItemText primary="Logs" />
            </ListItem>
            <ListItem button key="Settings" onClick={() => navigate('/dashboard/settings')} aria-label="Settings">
              <ListItemIcon><SettingsIcon /></ListItemIcon>
              <ListItemText primary="Settings" />
            </ListItem>
          </List>
        </Box>
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, p: 3, mt: 8, display: 'flex', gap: 3 }}>
        {/* Bulk actions bar, only for admin */}
        {role === 'admin' && (
          <Box sx={{ position: 'fixed', top: 80, left: 320, zIndex: 10, bgcolor: 'background.paper', p: 2, borderRadius: 2, boxShadow: 3, display: selected.length > 0 ? 'flex' : 'none', gap: 2, alignItems: 'center' }}>
            <Typography variant="subtitle1">Bulk Actions:</Typography>
            <Button variant="contained" color="primary" onClick={handleBulkLock} aria-label="Lock selected PCs">Lock</Button>
            <Button variant="contained" color="warning" onClick={handleBulkBlock} aria-label="Block site on selected PCs">Block Site</Button>
            <Button variant="contained" color="secondary" onClick={handleBulkBroadcast} aria-label="Broadcast message to selected PCs">Broadcast</Button>
            <Button onClick={() => setSelected([])} aria-label="Clear selected PCs">Clear</Button>
          </Box>
        )}
        <Routes>
          <Route path="/" element={<DashboardMain devices={devices} onDeviceClick={d => setSelectedDevice(devices.find(dev => dev._id === d._id))} onLock={handleLock} onBlock={handleBlock} selected={selected} onSelect={handleSelect} onSelectAll={handleSelectAll} allSelected={allSelected} labFilter={labFilter} setLabFilter={setLabFilter} search={search} setSearch={setSearch} groupFilter={groupFilter} setGroupFilter={setGroupFilter} onAssignGroup={onAssignGroup} />} />
          <Route path="logs" element={<LogsPage />} />
          <Route path="settings" element={<SettingsPage />} />
        </Routes>
        {/* Alerts Panel */}
        <Paper sx={{ flex: 1, p: 2, bgcolor: '#fff7f7', minWidth: 280, maxHeight: 600, overflow: 'auto', borderRadius: 2 }} elevation={4} aria-label="Alerts panel">
          <Typography variant="h6" color="error" sx={{ mb: 2, display: 'flex', alignItems: 'center' }}>
            <WarningIcon sx={{ mr: 1 }} /> Alerts
          </Typography>
          <Divider sx={{ mb: 1 }} />
          <MuiList aria-label="Alerts list">
            {devices.filter(d => d.isOnline).map(device => (
              <MuiListItem key={device._id} aria-label={`Alert for ${device.name}`}>
                <MuiListItemText
                  primary={<span><b>{device.name}</b>: {device.lastAlertMessage || 'No recent alerts.'}</span>}
                  secondary={`Last seen: ${friendlyTimeAgo(device.lastSeen)}`}
                />
              </MuiListItem>
            ))}
          </MuiList>
        </Paper>
        <DeviceDetailsModal open={!!selectedDevice} onClose={() => setSelectedDevice(null)} device={selectedDevice} onLock={handleLock} onBlock={handleBlock} onUpdateBlocklist={handleUpdateBlocklist} onUpdateProcList={handleUpdateProcList} onSendCommand={onSendCommand} />
        <BroadcastMessageModal open={broadcastOpen} onClose={() => setBroadcastOpen(false)} onSend={handleBroadcastSend} />
        <Dialog open={!!confirmAction} onClose={() => setConfirmAction(null)}>
          <DialogTitle>Confirm {confirmAction === 'lock' ? 'Lock' : 'Shutdown'}</DialogTitle>
          <DialogContent>
            <Typography>Are you sure you want to {confirmAction} {confirmDevice?.name}?</Typography>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setConfirmAction(null)}>Cancel</Button>
            <Button variant="contained" color={confirmAction === 'shutdown' ? 'error' : 'primary'} onClick={() => { onSendCommand(confirmDevice, confirmAction); setConfirmAction(null); }}>Yes, {confirmAction}</Button>
          </DialogActions>
        </Dialog>
        <Snackbar open={snackbarOpen} autoHideDuration={6000} onClose={() => setSnackbarOpen(false)}>
          <Alert onClose={() => setSnackbarOpen(false)} severity="warning" icon={<WarningAmberIcon />} sx={{ width: '100%', fontWeight: 700, fontSize: 16 }}>
            {snackbarMsg}
          </Alert>
        </Snackbar>
        <AlertsConfigModal open={alertsConfigOpen} onClose={() => setAlertsConfigOpen(false)} alertSettings={alertSettings} onSave={setAlertSettings} />
        <Popover
          open={!!activityAnchorEl}
          anchorEl={activityAnchorEl}
          onClose={() => { setActivityAnchorEl(null); setActivityLogs([]); setActivityDevice(null); }}
          anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
          transformOrigin={{ vertical: 'top', horizontal: 'right' }}
          PaperProps={{ sx: { minWidth: 340, maxWidth: 400 } }}
        >
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" sx={{ mb: 1 }}>Activity for {activityDevice?.name}</Typography>
            <List dense sx={{ maxHeight: 300, overflow: 'auto' }}>
              {activityLogs.length === 0 ? (
                <ListItem><ListItemText primary="No recent activity." /></ListItem>
              ) : (
                activityLogs.map(log => (
                  <ListItem key={log._id} sx={log.type === 'alert' ? { bgcolor: '#fff3e0' } : {}}>
                    <ListItemText
                      primary={<>
                        <b>{log.type.charAt(0).toUpperCase() + log.type.slice(1)}</b>: {log.message}
                      </>}
                      secondary={new Date(log.timestamp).toLocaleString()}
                    />
                  </ListItem>
                ))
              )}
            </List>
          </Box>
        </Popover>
        <Popover
          open={!!alertCenterAnchorEl}
          anchorEl={alertCenterAnchorEl}
          onClose={() => setAlertCenterAnchorEl(null)}
          anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
          transformOrigin={{ vertical: 'top', horizontal: 'right' }}
          PaperProps={{ sx: { minWidth: 340, maxWidth: 400 } }}
        >
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" sx={{ mb: 1 }}>Alert Center</Typography>
            <Box sx={{ display: 'flex', gap: 2, mb: 1 }}>
              <FormControl size="small" sx={{ minWidth: 120 }}>
                <InputLabel>Device</InputLabel>
                <Select value={alertDeviceFilter} label="Device" onChange={e => setAlertDeviceFilter(e.target.value)}>
                  <MenuItem value="">All</MenuItem>
                  {Array.from(new Set(alertLogs.map(a => a.deviceId?._id || a.pc))).map(id => {
                    const alert = alertLogs.find(a => (a.deviceId?._id || a.pc) === id);
                    return <MenuItem key={id} value={id}>{alert?.deviceId?.name || alert?.pc || id}</MenuItem>;
                  })}
                </Select>
              </FormControl>
              <TextField
                size="small"
                placeholder="Search alerts..."
                value={alertSearch}
                onChange={e => setAlertSearch(e.target.value)}
                sx={{ flex: 1 }}
              />
            </Box>
            <List dense sx={{ maxHeight: 300, overflow: 'auto' }}>
              {alertLogs.filter(alert =>
                (!alertDeviceFilter || (alert.deviceId?._id || alert.pc) === alertDeviceFilter) &&
                (!alertSearch || alert.message.toLowerCase().includes(alertSearch.toLowerCase()))
              ).length === 0 ? (
                <ListItem><ListItemText primary="No alerts." /></ListItem>
              ) : (
                alertLogs.filter(alert =>
                  (!alertDeviceFilter || (alert.deviceId?._id || alert.pc) === alertDeviceFilter) &&
                  (!alertSearch || alert.message.toLowerCase().includes(alertSearch.toLowerCase()))
                ).map(alert => (
                  <ListItem key={alert._id} sx={readAlertIds.includes(alert._id) ? { opacity: 0.5 } : { bgcolor: '#fff3e0' }}>
                    <ListItemText
                      primary={<>
                        <b>{alert.deviceId?.name || alert.pc || ''}</b>: {alert.message}
                      </>}
                      secondary={new Date(alert.timestamp).toLocaleString()}
                    />
                    {!readAlertIds.includes(alert._id) && (
                      <Button size="small" onClick={() => setReadAlertIds(ids => [...ids, alert._id])}>Mark as read</Button>
                    )}
                  </ListItem>
                ))
              )}
            </List>
          </Box>
        </Popover>
        <ScreenSharingModal
          open={screenSharingOpen}
          onClose={() => setScreenSharingOpen(false)}
          devices={devices}
          onStartSharing={handleStartScreenSharing}
          onStopSharing={handleStopScreenSharing}
        />
        <ExamModeModal
          open={examModeOpen}
          onClose={() => setExamModeOpen(false)}
          devices={devices}
          onStartExam={handleStartExamMode}
          onStopExam={handleStopExamMode}
          examActive={examModeActive}
        />
        <NetworkMonitoringModal
          open={networkMonitoringOpen}
          onClose={() => setNetworkMonitoringOpen(false)}
          devices={devices}
        />
      </Box>
    </Box>
  );
}

export default DashboardShell; 