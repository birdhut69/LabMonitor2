import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  AppBar, Toolbar, Typography, IconButton, Drawer, List, ListItem, ListItemIcon, ListItemText, Box, Grid, Card, CardContent, Chip, Button, Divider, Paper, List as MuiList, ListItem as MuiListItem, ListItemText as MuiListItemText, Dialog, DialogTitle, DialogContent, DialogActions, TextField, Snackbar, Alert, AlertTitle, DialogContentText, Checkbox, FormControlLabel, InputAdornment, Switch, Select, MenuItem, Avatar, Tooltip, Popover, FormControl, InputLabel, TableContainer, Table, TableHead, TableRow, TableCell, TableBody, Paper as MuiPaper, Alert as MuiAlert, LinearProgress, Badge, Fab, SpeedDial, SpeedDialAction, SpeedDialIcon, ListItemButton, Collapse, Accordion, AccordionSummary, AccordionDetails, Tabs, Tab, CircularProgress
} from '@mui/material';
import { TabContext, TabPanel } from '@mui/lab';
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
import MoreVertIcon from '@mui/icons-material/MoreVert';
import Timeline from '@mui/lab/Timeline';
import TimelineItem from '@mui/lab/TimelineItem';
import TimelineSeparator from '@mui/lab/TimelineSeparator';
import TimelineConnector from '@mui/lab/TimelineConnector';
import TimelineContent from '@mui/lab/TimelineContent';
import TimelineDot from '@mui/lab/TimelineDot';
import LogsPage from './LogsPage';
import SettingsPage from './SettingsPage';
import RecentDevicesModal from './RecentDevicesModal';
import ReportExportModal from '../components/ReportExportModal';
import ScreenViewingModal from '../components/ScreenViewingModal';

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
import NotificationsActiveIcon from '@mui/icons-material/NotificationsActive';
import NotificationsOffIcon from '@mui/icons-material/NotificationsOff';
import RefreshIcon from '@mui/icons-material/Refresh';
import DownloadIcon from '@mui/icons-material/Download';
import RecentIcon from '@mui/icons-material/AccessTime';
import OfflineIcon from '@mui/icons-material/WifiOff';
import UploadIcon from '@mui/icons-material/Upload';
import AssessmentIcon from '@mui/icons-material/Assessment';
import ReportIcon from '@mui/icons-material/Report';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import InfoIcon from '@mui/icons-material/Info';
import BlockIcon from '@mui/icons-material/Block';
import ErrorIcon from '@mui/icons-material/Error';
import PersonIcon from '@mui/icons-material/Person';
import HistoryIcon from '@mui/icons-material/History';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import Brightness4Icon from '@mui/icons-material/Brightness4';
import Brightness7Icon from '@mui/icons-material/Brightness7';
import PhotoCameraIcon from '@mui/icons-material/PhotoCamera';
import StorageIcon from '@mui/icons-material/Storage';
import Pagination from '@mui/material/Pagination';

// Import theme context
import { useTheme } from '../context/ThemeContext';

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
            <MuiListItem key={proc.pid || idx}>
              <MuiListItemText 
                primary={typeof proc === 'object' ? `${proc.name} (PID: ${proc.pid})` : proc}
                secondary={typeof proc === 'object' ? `CPU: ${proc.cpu}% | Mem: ${proc.memory} MB` : ''}
              />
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
          {(localBlocklist || []).map((domain) => (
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
          {(localProcList || []).map((proc) => (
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
          <Typography variant="body2" color="text.secondary" component="div">No history available.</Typography>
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

function DashboardMain({ devices, onDeviceClick, onLock, onBlock, selected, onSelect, onSelectAll, allSelected, labFilter, setLabFilter, search, setSearch, groupFilter, setGroupFilter, onAssignGroup, onQuickAction }) {
  const [currentPage, setCurrentPage] = useState(1);
  const [devicesPerPage] = useState(12); // Show 12 devices per page (3x4 grid)
  const [viewMode, setViewMode] = useState('grid'); // 'grid' or 'list'
  const [sortBy, setSortBy] = useState('name'); // 'name', 'status', 'cpu', 'memory'
  const [sortOrder, setSortOrder] = useState('asc'); // 'asc' or 'desc'

  // Show all devices, but style offline ones differently
  const filteredDevices = devices.filter(d =>
    (labFilter ? d.lab === labFilter : true) &&
    (search ? (d.name.toLowerCase().includes(search.toLowerCase()) || d.ip.includes(search)) : true) &&
    (groupFilter ? d.group === groupFilter : true)
  );

  // Sort devices
  const sortedDevices = [...filteredDevices].sort((a, b) => {
    let aValue, bValue;
    
    switch (sortBy) {
      case 'name':
        aValue = a.name.toLowerCase();
        bValue = b.name.toLowerCase();
        break;
      case 'status':
        aValue = a.isOnline ? 1 : 0;
        bValue = b.isOnline ? 1 : 0;
        break;
      case 'cpu':
        aValue = a.cpu || 0;
        bValue = b.cpu || 0;
        break;
      case 'memory':
        aValue = a.memory || 0;
        bValue = b.memory || 0;
        break;
      default:
        aValue = a.name.toLowerCase();
        bValue = b.name.toLowerCase();
    }
    
    if (sortOrder === 'asc') {
      return aValue > bValue ? 1 : -1;
    } else {
      return aValue < bValue ? 1 : -1;
    }
  });

  // Pagination
  const indexOfLastDevice = currentPage * devicesPerPage;
  const indexOfFirstDevice = indexOfLastDevice - devicesPerPage;
  const currentDevices = sortedDevices.slice(indexOfFirstDevice, indexOfLastDevice);
  const totalPages = Math.ceil(sortedDevices.length / devicesPerPage);

  // Reset to first page when filters change
  useEffect(() => {
    setCurrentPage(1);
  }, [labFilter, search, groupFilter, sortBy, sortOrder]);

  const handlePageChange = (event, value) => {
    setCurrentPage(value);
  };

  const handleSort = (newSortBy) => {
    if (sortBy === newSortBy) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(newSortBy);
      setSortOrder('asc');
    }
  };

  return (
    <Box sx={{ flex: 3 }}>
      {/* Enhanced Controls Bar */}
      <Box sx={{ 
        display: 'flex', 
        alignItems: 'center', 
        mb: 3, 
        gap: 2, 
        flexWrap: 'wrap',
        p: 2,
        bgcolor: 'background.paper',
        borderRadius: 2,
        boxShadow: 1
      }}>
        {/* Select All */}
        <FormControlLabel
          control={<Checkbox checked={allSelected} onChange={onSelectAll} />}
          label="Select All"
          sx={{ minWidth: 'fit-content' }}
        />

        {/* Lab Filters */}
        <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
          {['Lab A', 'Lab B', 'Lab C'].map(lab => (
            <Tooltip key={lab} title={`Show only ${lab}`} arrow>
              <Chip
                label={lab}
                color={labFilter === lab ? 'primary' : 'default'}
                variant={labFilter === lab ? 'filled' : 'outlined'}
                onClick={() => setLabFilter(labFilter === lab ? '' : lab)}
                icon={<MeetingRoomIcon />}
                sx={{ 
                  cursor: 'pointer',
                  '&:hover': { bgcolor: 'primary.light', color: 'white' }
                }}
              />
            </Tooltip>
          ))}
        </Box>

        {/* Search */}
        <TextField
          size="small"
          placeholder="Search devices..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <SearchIcon />
              </InputAdornment>
            ),
          }}
          sx={{ minWidth: 200 }}
        />

        {/* Group Filter */}
        <FormControl size="small" sx={{ minWidth: 120 }}>
          <InputLabel>Group</InputLabel>
          <Select
            value={groupFilter}
            onChange={e => setGroupFilter(e.target.value)}
            label="Group"
          >
            <MenuItem value="">All Groups</MenuItem>
            {devices.map(d => d.group).filter((group, index, self) => group && self.indexOf(group) === index).map(group => 
              <MenuItem key={group} value={group}>{group}</MenuItem>
            )}
          </Select>
        </FormControl>

        {/* View Mode Toggle */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <Tooltip title="Grid View" arrow>
            <IconButton
              onClick={() => setViewMode('grid')}
              color={viewMode === 'grid' ? 'primary' : 'default'}
            >
              <DashboardIcon />
            </IconButton>
          </Tooltip>
          <Tooltip title="List View" arrow>
            <IconButton
              onClick={() => setViewMode('list')}
              color={viewMode === 'list' ? 'primary' : 'default'}
            >
              <ListAltIcon />
            </IconButton>
          </Tooltip>
        </Box>

        {/* Sort Controls */}
        <FormControl size="small" sx={{ minWidth: 120 }}>
          <InputLabel>Sort By</InputLabel>
          <Select
            value={sortBy}
            onChange={e => handleSort(e.target.value)}
            label="Sort By"
          >
            <MenuItem value="name">Name</MenuItem>
            <MenuItem value="status">Status</MenuItem>
            <MenuItem value="cpu">CPU Usage</MenuItem>
            <MenuItem value="memory">Memory Usage</MenuItem>
          </Select>
        </FormControl>

        {/* Sort Order */}
        <Tooltip title={`Sort ${sortOrder === 'asc' ? 'Descending' : 'Ascending'}`} arrow>
          <IconButton onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}>
            {sortOrder === 'asc' ? <ChevronLeftIcon /> : <ChevronLeftIcon sx={{ transform: 'rotate(180deg)' }} />}
          </IconButton>
        </Tooltip>
      </Box>

      {/* Results Summary */}
      <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="body2" color="text.secondary">
          Showing {indexOfFirstDevice + 1}-{Math.min(indexOfLastDevice, sortedDevices.length)} of {sortedDevices.length} devices
          {filteredDevices.length !== devices.length && ` (filtered from ${devices.length} total)`}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {sortedDevices.filter(d => d.isOnline).length} online, {sortedDevices.filter(d => !d.isOnline).length} offline
        </Typography>
      </Box>

      {/* No Devices Message */}
      {sortedDevices.length === 0 ? (
        <Box sx={{ 
          textAlign: 'center', 
          mt: 8, 
          p: 4,
          bgcolor: 'background.paper',
          borderRadius: 2,
          boxShadow: 1
        }}>
          <ComputerIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" color="text.secondary" gutterBottom>
            No devices found
          </Typography>
          <Typography variant="body2" color="text.secondary">
            {devices.length === 0 
              ? 'No devices are connected to the system.' 
              : 'No devices match your current filters. Try adjusting your search or filters.'
            }
          </Typography>
          {(search || labFilter || groupFilter) && (
            <Button 
              variant="outlined" 
              onClick={() => {
                setSearch('');
                setLabFilter('');
                setGroupFilter('');
              }}
              sx={{ mt: 2 }}
            >
              Clear All Filters
            </Button>
          )}
        </Box>
      ) : (
        <>
          {/* Device Grid/List */}
          {viewMode === 'grid' ? (
            <Grid container spacing={3} justifyContent="flex-start">
              {currentDevices.map(device => (
                <Grid xs={12} sm={6} md={4} lg={3} key={device._id}>
                  <DeviceCard
                    device={device}
                    onDeviceClick={onDeviceClick}
                    onQuickAction={onQuickAction}
                    selected={selected.includes(device._id)}
                    onSelect={() => onSelect(device._id)}
                  />
                </Grid>
              ))}
            </Grid>
          ) : (
            <Box sx={{ bgcolor: 'background.paper', borderRadius: 2, overflow: 'hidden', boxShadow: 1 }}>
              {currentDevices.map((device, index) => (
                <DeviceListItem
                  key={device._id}
                  device={device}
                  onDeviceClick={onDeviceClick}
                  onQuickAction={onQuickAction}
                  selected={selected.includes(device._id)}
                  onSelect={() => onSelect(device._id)}
                  isLast={index === currentDevices.length - 1}
                />
              ))}
            </Box>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
              <Pagination
                count={totalPages}
                page={currentPage}
                onChange={handlePageChange}
                color="primary"
                size="large"
                showFirstButton
                showLastButton
              />
            </Box>
          )}
        </>
      )}
    </Box>
  );
}

// Enhanced Device Card Component
const DeviceCard = ({ device, onDeviceClick, onQuickAction, selected, onSelect }) => {
  const { mode } = useTheme();
  const [showQuickActions, setShowQuickActions] = useState(false);
  const [showActionMenu, setShowActionMenu] = useState(false);
  const [anchorEl, setAnchorEl] = useState(null);
  const [recentlyUpdated, setRecentlyUpdated] = useState(false);

  // Check if device was recently updated (within last 10 seconds)
  useEffect(() => {
    if (device.lastSeen) {
      const lastSeen = new Date(device.lastSeen);
      const now = new Date();
      const timeDiff = now - lastSeen;
      setRecentlyUpdated(timeDiff < 10000); // 10 seconds
      
      // Clear the indicator after 10 seconds
      if (timeDiff < 10000) {
        const timer = setTimeout(() => setRecentlyUpdated(false), 10000 - timeDiff);
        return () => clearTimeout(timer);
      }
    }
  }, [device.lastSeen]);

  const isDark = mode === 'dark';
  const isOnline = device.isOnline;
  const cpuUsage = device.cpu || 0;
  const memoryUsage = device.memory || 0;

  return (
    <Card
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        cursor: isOnline ? 'pointer' : 'not-allowed',
        transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
        position: 'relative',
        overflow: 'hidden',
        borderRadius: 3,
        background: isOnline 
          ? (isDark 
              ? 'linear-gradient(135deg, rgba(26, 26, 26, 0.95) 0%, rgba(33, 150, 243, 0.1) 100%)' 
              : 'linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(33, 150, 243, 0.05) 100%)')
          : (isDark 
              ? 'linear-gradient(135deg, rgba(26, 26, 26, 0.8) 0%, rgba(180, 180, 180, 0.1) 100%)' 
              : 'linear-gradient(135deg, rgba(255, 255, 255, 0.8) 0%, rgba(180, 180, 180, 0.05) 100%)'),
        border: isOnline 
          ? `2px solid ${isDark ? 'rgba(76, 175, 80, 0.6)' : 'rgba(76, 175, 80, 0.8)'}`
          : `2px solid ${isDark ? 'rgba(244, 67, 54, 0.6)' : 'rgba(244, 67, 54, 0.8)'}`,
        opacity: isOnline ? 1 : 0.6,
        backdropFilter: 'blur(10px)',
        '&:hover': isOnline ? {
          transform: 'translateY(-8px) scale(1.02)',
          boxShadow: isDark 
            ? '0 20px 40px rgba(0, 0, 0, 0.4), 0 0 20px rgba(76, 175, 80, 0.3)' 
            : '0 20px 40px rgba(0, 0, 0, 0.15), 0 0 20px rgba(76, 175, 80, 0.2)',
          border: `2px solid ${isDark ? 'rgba(76, 175, 80, 0.8)' : 'rgba(76, 175, 80, 1)'}`,
          '& .action-buttons': {
            opacity: 1,
            transform: 'translateY(0)',
          },
          '& .device-avatar': {
            transform: 'scale(1.1) rotate(5deg)',
            boxShadow: isDark 
              ? '0 8px 25px rgba(25, 118, 210, 0.4)' 
              : '0 8px 25px rgba(25, 118, 210, 0.3)',
          },
          '& .status-indicator': {
            width: '100%',
            opacity: 1,
          },
        } : {},
        '&::before': {
          content: '""',
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: isOnline 
            ? (isDark 
                ? 'radial-gradient(circle at 20% 80%, rgba(76, 175, 80, 0.1) 0%, transparent 50%)' 
                : 'radial-gradient(circle at 20% 80%, rgba(76, 175, 80, 0.05) 0%, transparent 50%)')
            : (isDark 
                ? 'radial-gradient(circle at 20% 80%, rgba(244, 67, 54, 0.1) 0%, transparent 50%)' 
                : 'radial-gradient(circle at 20% 80%, rgba(244, 67, 54, 0.05) 0%, transparent 50%)'),
          pointerEvents: 'none',
          transition: 'all 0.4s ease',
        },
      }}
      onClick={() => isOnline && onDeviceClick(device)}
      onMouseEnter={() => isOnline && setShowQuickActions(true)}
      onMouseLeave={() => {
        setShowQuickActions(false);
        setShowActionMenu(false);
        setAnchorEl(null);
      }}
    >
      {/* Enhanced Status Indicator */}
      <Box
        className="status-indicator"
        sx={{
          position: 'absolute',
          top: 0,
          left: 0,
          height: 4,
          width: isOnline ? '60%' : '30%',
          background: isOnline 
            ? (isDark 
                ? 'linear-gradient(90deg, #4caf50 0%, #66bb6a 50%, #81c784 100%)' 
                : 'linear-gradient(90deg, #4caf50 0%, #66bb6a 50%, #81c784 100%)')
            : (isDark 
                ? 'linear-gradient(90deg, #f44336 0%, #ef5350 50%, #e57373 100%)' 
                : 'linear-gradient(90deg, #f44336 0%, #ef5350 50%, #e57373 100%)'),
          zIndex: 1,
          transition: 'all 0.4s ease',
          opacity: 0.8,
          borderRadius: '0 0 4px 0',
          boxShadow: isOnline 
            ? (isDark 
                ? '0 0 10px rgba(76, 175, 80, 0.5)' 
                : '0 0 10px rgba(76, 175, 80, 0.3)')
            : (isDark 
                ? '0 0 10px rgba(244, 67, 54, 0.5)' 
                : '0 0 10px rgba(244, 67, 54, 0.3)'),
        }}
      />

      {/* Enhanced Recently Updated Indicator */}
      {recentlyUpdated && (
        <Box
          sx={{
            position: 'absolute',
            top: 6,
            right: 6,
            width: 12,
            height: 12,
            borderRadius: '50%',
            background: isDark 
              ? 'linear-gradient(135deg, #4caf50 0%, #66bb6a 100%)' 
              : 'linear-gradient(135deg, #4caf50 0%, #66bb6a 100%)',
            animation: 'pulse 2s infinite',
            zIndex: 3,
            boxShadow: isDark 
              ? '0 0 15px rgba(76, 175, 80, 0.6)' 
              : '0 0 15px rgba(76, 175, 80, 0.4)',
            '@keyframes pulse': {
              '0%': {
                transform: 'scale(1)',
                boxShadow: isDark 
                  ? '0 0 0 0 rgba(76, 175, 80, 0.7)' 
                  : '0 0 0 0 rgba(76, 175, 80, 0.5)',
              },
              '50%': {
                transform: 'scale(1.2)',
                boxShadow: isDark 
                  ? '0 0 0 8px rgba(76, 175, 80, 0.3)' 
                  : '0 0 0 8px rgba(76, 175, 80, 0.2)',
              },
              '100%': {
                transform: 'scale(1)',
                boxShadow: isDark 
                  ? '0 0 0 0 rgba(76, 175, 80, 0.7)' 
                  : '0 0 0 0 rgba(76, 175, 80, 0.5)',
              },
            },
          }}
        />
      )}

      {/* Selection Checkbox */}
      <Checkbox
        checked={selected}
        onClick={e => { e.stopPropagation(); onSelect(); }}
        sx={{ position: 'absolute', top: 8, left: 8, zIndex: 2 }}
        disabled={!device.isOnline}
      />

      {/* Action Menu Button */}
      {device.isOnline && (
        <IconButton
          size="small"
          sx={{
            position: 'absolute',
            top: 8,
            right: 8,
            zIndex: 2,
            bgcolor: 'rgba(255,255,255,0.9)',
            '&:hover': { bgcolor: 'white' }
          }}
          onClick={(e) => {
            e.stopPropagation();
            setAnchorEl(e.currentTarget);
            setShowActionMenu(!showActionMenu);
          }}
        >
          <MoreVertIcon />
        </IconButton>
      )}

      <CardContent sx={{ pt: 6, pb: 2, flex: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Enhanced Device Header */}
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 3, gap: 2 }}>
          <Avatar 
            className="device-avatar"
            sx={{ 
              bgcolor: isOnline 
                ? (isDark ? 'primary.light' : 'primary.main')
                : (isDark ? 'grey.600' : 'grey.500'), 
              width: 48, 
              height: 48,
              boxShadow: isDark 
                ? '0 4px 15px rgba(25, 118, 210, 0.3)' 
                : '0 4px 15px rgba(25, 118, 210, 0.2)',
              border: `3px solid ${isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(255, 255, 255, 0.8)'}`,
              transition: 'all 0.4s cubic-bezier(0.4, 0, 0.2, 1)',
              position: 'relative',
              '&::after': {
                content: '""',
                position: 'absolute',
                top: -2,
                left: -2,
                right: -2,
                bottom: -2,
                borderRadius: '50%',
                background: isOnline 
                  ? (isDark 
                      ? 'linear-gradient(45deg, rgba(76, 175, 80, 0.3), rgba(25, 118, 210, 0.3))' 
                      : 'linear-gradient(45deg, rgba(76, 175, 80, 0.2), rgba(25, 118, 210, 0.2))')
                  : 'transparent',
                zIndex: -1,
                opacity: 0,
                transition: 'opacity 0.4s ease',
              },
              '&:hover::after': {
                opacity: 1,
              },
            }}
          >
            <ComputerIcon sx={{ 
              fontSize: 24,
              filter: isDark ? 'drop-shadow(0 0 4px rgba(255, 255, 255, 0.3))' : 'none',
            }} />
          </Avatar>
          <Box sx={{ flex: 1, minWidth: 0 }}>
            <Typography 
              variant="h6" 
              sx={{ 
                fontWeight: 700, 
                color: isDark ? 'primary.light' : 'primary.main', 
                fontSize: '1.1rem',
                textShadow: isDark ? '0 0 8px rgba(25, 118, 210, 0.3)' : 'none',
                mb: 0.5,
              }} 
              noWrap
            >
              {device.name}
            </Typography>
            <Typography 
              variant="body2" 
              color="text.secondary" 
              sx={{ 
                fontSize: '0.8rem',
                fontFamily: 'monospace',
                letterSpacing: '0.5px',
                opacity: 0.8,
              }} 
              noWrap
            >
              {device.ip}
            </Typography>
          </Box>
        </Box>

        {/* Enhanced Lab Badge */}
        <Chip 
          icon={<MeetingRoomIcon />} 
          label={device.lab || 'Unknown Lab'} 
          size="small" 
          color={device.lab === 'Lab A' ? 'primary' : device.lab === 'Lab B' ? 'success' : 'warning'} 
          sx={{ 
            mb: 2, 
            fontWeight: 600, 
            alignSelf: 'flex-start',
            boxShadow: isDark ? '0 2px 8px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.1)',
            border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : 'none',
          }} 
        />

        {/* Enhanced Status and Metrics */}
        <Box sx={{ width: '100%', mb: 3 }}>
          {/* Status Chip */}
          <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
            <Chip 
              label={isOnline ? '🟢 Online' : '🔴 Offline'} 
              color={isOnline ? 'success' : 'error'} 
              size="small"
              sx={{ 
                fontWeight: 600,
                fontSize: '0.8rem',
                boxShadow: isDark ? '0 2px 8px rgba(0, 0, 0, 0.3)' : '0 2px 8px rgba(0, 0, 0, 0.1)',
                border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : 'none',
              }}
            />
          </Box>
          
          {/* Resource Usage Chips */}
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', justifyContent: 'center' }}>
            <Chip 
              label={`CPU: ${cpuUsage}%`} 
              color={cpuUsage > 80 ? 'error' : cpuUsage > 60 ? 'warning' : 'primary'} 
              size="small"
              variant="outlined"
              sx={{ 
                fontWeight: 500,
                fontSize: '0.75rem',
                borderWidth: '1.5px',
                boxShadow: isDark ? '0 2px 6px rgba(0, 0, 0, 0.2)' : '0 2px 6px rgba(0, 0, 0, 0.05)',
                '&:hover': {
                  transform: 'translateY(-1px)',
                  boxShadow: isDark ? '0 4px 12px rgba(0, 0, 0, 0.3)' : '0 4px 12px rgba(0, 0, 0, 0.1)',
                },
                transition: 'all 0.3s ease',
              }}
            />
            <Chip 
              label={`RAM: ${memoryUsage}%`} 
              color={memoryUsage > 80 ? 'error' : memoryUsage > 60 ? 'warning' : 'primary'} 
              size="small"
              variant="outlined"
              sx={{ 
                fontWeight: 500,
                fontSize: '0.75rem',
                borderWidth: '1.5px',
                boxShadow: isDark ? '0 2px 6px rgba(0, 0, 0, 0.2)' : '0 2px 6px rgba(0, 0, 0, 0.05)',
                '&:hover': {
                  transform: 'translateY(-1px)',
                  boxShadow: isDark ? '0 4px 12px rgba(0, 0, 0, 0.3)' : '0 4px 12px rgba(0, 0, 0, 0.1)',
                },
                transition: 'all 0.3s ease',
              }}
            />
          </Box>
        </Box>

        {/* Enhanced Process Count */}
        <Box sx={{ 
          display: 'flex', 
          alignItems: 'center', 
          gap: 1.5, 
          mb: 2,
          p: 1.5,
          borderRadius: 2,
          bgcolor: isDark ? 'rgba(255, 255, 255, 0.03)' : 'rgba(0, 0, 0, 0.02)',
          border: isDark ? '1px solid rgba(255, 255, 255, 0.05)' : '1px solid rgba(0, 0, 0, 0.05)',
        }}>
          <PlayArrowIcon sx={{ 
            fontSize: 18, 
            color: isDark ? 'primary.light' : 'primary.main',
            filter: isDark ? 'drop-shadow(0 0 4px rgba(25, 118, 210, 0.3))' : 'none',
          }} />
          <Typography 
            variant="body2" 
            color="text.secondary" 
            component="div"
            sx={{ 
              fontWeight: 500,
              fontSize: '0.85rem',
            }}
          >
            {device.processes?.length || 0} processes
          </Typography>
        </Box>

        {/* Enhanced Last Seen */}
        {device.lastSeen && (
          <Typography 
            variant="caption" 
            color="text.secondary" 
            sx={{ 
              mb: 2, 
              textAlign: 'center',
              fontSize: '0.75rem',
              fontFamily: 'monospace',
              letterSpacing: '0.5px',
              opacity: 0.7,
              p: 1,
              borderRadius: 1,
              bgcolor: isDark ? 'rgba(255, 255, 255, 0.02)' : 'rgba(0, 0, 0, 0.02)',
            }}
          >
            Last seen: {friendlyTimeAgo(device.lastSeen)}
          </Typography>
        )}

        {/* Action Buttons */}
        {device.isOnline && (
          <Box 
            className="action-buttons"
            sx={{ 
              mt: 'auto',
              display: 'flex',
              gap: 1,
              opacity: 0,
              transform: 'translateY(10px)',
              transition: 'all 0.3s ease',
            }}
          >
            <Button
              variant="outlined"
              size="small"
              startIcon={<VisibilityIcon />}
              onClick={(e) => {
                e.stopPropagation();
                onQuickAction(device, 'view_screen');
              }}
              sx={{ 
                flex: 1,
                borderColor: 'secondary.main',
                color: 'secondary.main',
                '&:hover': {
                  borderColor: 'secondary.dark',
                  backgroundColor: 'secondary.main',
                  color: 'white'
                }
              }}
            >
              View
            </Button>
            <Button
              variant="outlined"
              size="small"
              startIcon={<PowerOffIcon />}
              onClick={(e) => {
                e.stopPropagation();
                onQuickAction(device, 'lock');
              }}
              sx={{ 
                flex: 1,
                borderColor: 'primary.main',
                color: 'primary.main',
                '&:hover': {
                  borderColor: 'primary.dark',
                  backgroundColor: 'primary.main',
                  color: 'white'
                }
              }}
            >
              Lock
            </Button>
          </Box>
        )}

        {/* Enhanced Quick Actions Overlay */}
        {showQuickActions && device.isOnline && (
          <Box
            sx={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              bottom: 0,
              background: isDark 
                ? 'linear-gradient(135deg, rgba(0,0,0,0.95) 0%, rgba(26, 26, 26, 0.98) 50%, rgba(0,0,0,0.95) 100%)'
                : 'linear-gradient(135deg, rgba(0,0,0,0.92) 0%, rgba(33, 33, 33, 0.95) 50%, rgba(0,0,0,0.92) 100%)',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              alignItems: 'center',
              gap: 2,
              p: 3,
              borderRadius: 2,
              zIndex: 10,
              backdropFilter: 'blur(12px)',
              border: isDark 
                ? '1px solid rgba(255, 255, 255, 0.1)' 
                : '1px solid rgba(255, 255, 255, 0.2)',
              boxShadow: isDark 
                ? '0 20px 40px rgba(0, 0, 0, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.1)' 
                : '0 20px 40px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.2)',
              animation: 'fadeInScale 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
              '@keyframes fadeInScale': {
                '0%': {
                  opacity: 0,
                  transform: 'scale(0.9)',
                },
                '100%': {
                  opacity: 1,
                  transform: 'scale(1)',
                },
              },
              '&::before': {
                content: '""',
                position: 'absolute',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                background: isDark 
                  ? 'radial-gradient(circle at 50% 50%, rgba(25, 118, 210, 0.1) 0%, transparent 70%)' 
                  : 'radial-gradient(circle at 50% 50%, rgba(25, 118, 210, 0.05) 0%, transparent 70%)',
                pointerEvents: 'none',
                borderRadius: 2,
              },
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Enhanced Title */}
            <Typography 
              variant="h5" 
              sx={{ 
                mb: 3, 
                textAlign: 'center',
                fontWeight: 700,
                color: 'white',
                textShadow: '0 2px 8px rgba(0, 0, 0, 0.5)',
                letterSpacing: '1px',
                position: 'relative',
                '&::after': {
                  content: '""',
                  position: 'absolute',
                  bottom: -8,
                  left: '50%',
                  transform: 'translateX(-50%)',
                  width: 40,
                  height: 2,
                  background: 'linear-gradient(90deg, transparent 0%, rgba(255, 255, 255, 0.6) 50%, transparent 100%)',
                  borderRadius: 1,
                },
              }}
            >
              Quick Actions
            </Typography>
            
            {/* Enhanced Quick Action Buttons Grid */}
            <Box sx={{ 
              display: 'grid', 
              gridTemplateColumns: 'repeat(3, 1fr)', 
              gap: 2, 
              width: '100%',
              maxWidth: 280,
            }}>
              {/* Lock Screen */}
              <Tooltip title="Lock Screen" placement="top">
                <IconButton
                  size="large"
                  onClick={() => onQuickAction(device, 'lock')}
                  sx={{ 
                    width: 64,
                    height: 64,
                    background: 'linear-gradient(135deg, #1976d2 0%, #1565c0 100%)',
                    color: 'white',
                    boxShadow: '0 4px 15px rgba(25, 118, 210, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)',
                    border: '2px solid rgba(255, 255, 255, 0.2)',
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    '&:hover': { 
                      background: 'linear-gradient(135deg, #1565c0 0%, #0d47a1 100%)',
                      transform: 'translateY(-4px) scale(1.05)',
                      boxShadow: '0 8px 25px rgba(25, 118, 210, 0.5), 0 4px 8px rgba(0, 0, 0, 0.3)',
                    },
                    '&:active': {
                      transform: 'translateY(-2px) scale(1.02)',
                    },
                  }}
                >
                  <PowerOffIcon sx={{ fontSize: 28 }} />
                </IconButton>
              </Tooltip>

              {/* Show Message */}
              <Tooltip title="Send Message" placement="top">
                <IconButton
                  size="large"
                  onClick={() => onQuickAction(device, 'show_message')}
                  sx={{ 
                    width: 64,
                    height: 64,
                    background: 'linear-gradient(135deg, #0288d1 0%, #0277bd 100%)',
                    color: 'white',
                    boxShadow: '0 4px 15px rgba(2, 136, 209, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)',
                    border: '2px solid rgba(255, 255, 255, 0.2)',
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    '&:hover': { 
                      background: 'linear-gradient(135deg, #0277bd 0%, #01579b 100%)',
                      transform: 'translateY(-4px) scale(1.05)',
                      boxShadow: '0 8px 25px rgba(2, 136, 209, 0.5), 0 4px 8px rgba(0, 0, 0, 0.3)',
                    },
                    '&:active': {
                      transform: 'translateY(-2px) scale(1.02)',
                    },
                  }}
                >
                  <MessageIcon sx={{ fontSize: 28 }} />
                </IconButton>
              </Tooltip>

              {/* View Screen */}
              <Tooltip title="View Screen" placement="top">
                <IconButton
                  size="large"
                  onClick={() => onQuickAction(device, 'view_screen')}
                  sx={{ 
                    width: 64,
                    height: 64,
                    background: 'linear-gradient(135deg, #e91e63 0%, #c2185b 100%)',
                    color: 'white',
                    boxShadow: '0 4px 15px rgba(233, 30, 99, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)',
                    border: '2px solid rgba(255, 255, 255, 0.2)',
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    '&:hover': { 
                      background: 'linear-gradient(135deg, #c2185b 0%, #880e4f 100%)',
                      transform: 'translateY(-4px) scale(1.05)',
                      boxShadow: '0 8px 25px rgba(233, 30, 99, 0.5), 0 4px 8px rgba(0, 0, 0, 0.3)',
                    },
                    '&:active': {
                      transform: 'translateY(-2px) scale(1.02)',
                    },
                  }}
                >
                  <VisibilityIcon sx={{ fontSize: 28 }} />
                </IconButton>
              </Tooltip>

              {/* Kill Chrome */}
              <Tooltip title="Kill Chrome" placement="bottom">
                <IconButton
                  size="large"
                  onClick={() => onQuickAction(device, 'kill_chrome')}
                  sx={{ 
                    width: 64,
                    height: 64,
                    background: 'linear-gradient(135deg, #f44336 0%, #d32f2f 100%)',
                    color: 'white',
                    boxShadow: '0 4px 15px rgba(244, 67, 54, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)',
                    border: '2px solid rgba(255, 255, 255, 0.2)',
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    '&:hover': { 
                      background: 'linear-gradient(135deg, #d32f2f 0%, #b71c1c 100%)',
                      transform: 'translateY(-4px) scale(1.05)',
                      boxShadow: '0 8px 25px rgba(244, 67, 54, 0.5), 0 4px 8px rgba(0, 0, 0, 0.3)',
                    },
                    '&:active': {
                      transform: 'translateY(-2px) scale(1.02)',
                    },
                  }}
                >
                  <DeleteIcon sx={{ fontSize: 28 }} />
                </IconButton>
              </Tooltip>

              {/* Block Chrome */}
              <Tooltip title="Block Chrome" placement="bottom">
                <IconButton
                  size="large"
                  onClick={() => onQuickAction(device, 'block_chrome')}
                  sx={{ 
                    width: 64,
                    height: 64,
                    background: 'linear-gradient(135deg, #ff9800 0%, #f57c00 100%)',
                    color: 'white',
                    boxShadow: '0 4px 15px rgba(255, 152, 0, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)',
                    border: '2px solid rgba(255, 255, 255, 0.2)',
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    '&:hover': { 
                      background: 'linear-gradient(135deg, #f57c00 0%, #ef6c00 100%)',
                      transform: 'translateY(-4px) scale(1.05)',
                      boxShadow: '0 8px 25px rgba(255, 152, 0, 0.5), 0 4px 8px rgba(0, 0, 0, 0.3)',
                    },
                    '&:active': {
                      transform: 'translateY(-2px) scale(1.02)',
                    },
                  }}
                >
                  <BlockIcon sx={{ fontSize: 28 }} />
                </IconButton>
              </Tooltip>

              {/* Shutdown */}
              <Tooltip title="Shutdown" placement="bottom">
                <IconButton
                  size="large"
                  onClick={() => onQuickAction(device, 'shutdown')}
                  sx={{ 
                    width: 64,
                    height: 64,
                    background: 'linear-gradient(135deg, #d32f2f 0%, #b71c1c 100%)',
                    color: 'white',
                    boxShadow: '0 4px 15px rgba(211, 47, 47, 0.4), 0 2px 4px rgba(0, 0, 0, 0.2)',
                    border: '2px solid rgba(255, 255, 255, 0.2)',
                    transition: 'all 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
                    '&:hover': { 
                      background: 'linear-gradient(135deg, #b71c1c 0%, #8e0000 100%)',
                      transform: 'translateY(-4px) scale(1.05)',
                      boxShadow: '0 8px 25px rgba(211, 47, 47, 0.5), 0 4px 8px rgba(0, 0, 0, 0.3)',
                    },
                    '&:active': {
                      transform: 'translateY(-2px) scale(1.02)',
                    },
                  }}
                >
                  <PowerSettingsNewIcon sx={{ fontSize: 28 }} />
                </IconButton>
              </Tooltip>
            </Box>

            {/* Close Hint */}
            <Typography 
              variant="caption" 
              sx={{ 
                mt: 2,
                color: 'rgba(255, 255, 255, 0.6)',
                fontSize: '0.75rem',
                textAlign: 'center',
                fontStyle: 'italic',
              }}
            >
              Click outside to close
            </Typography>
          </Box>
        )}

        {/* Action Menu Popover */}
        {device.isOnline && (
          <Popover
            open={showActionMenu}
            anchorEl={anchorEl}
            onClose={() => {
              setShowActionMenu(false);
              setAnchorEl(null);
            }}
            anchorOrigin={{
              vertical: 'bottom',
              horizontal: 'right',
            }}
            transformOrigin={{
              vertical: 'top',
              horizontal: 'right',
            }}
            sx={{ zIndex: 1000 }}
          >
            <Box sx={{ p: 1, minWidth: 200 }}>
              <Typography variant="subtitle2" sx={{ p: 1, fontWeight: 600, borderBottom: '1px solid', borderColor: 'divider' }}>
                Device Actions
              </Typography>
              
              <List dense>
                <ListItem button onClick={() => { onQuickAction(device, 'view_screen'); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><VisibilityIcon color="secondary" /></ListItemIcon>
                  <ListItemText primary="View Screen" />
                </ListItem>
                <ListItem button onClick={() => { onQuickAction(device, 'lock'); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><PowerOffIcon color="primary" /></ListItemIcon>
                  <ListItemText primary="Lock Screen" />
                </ListItem>
                <ListItem button onClick={() => { onQuickAction(device, 'show_message'); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><MessageIcon color="info" /></ListItemIcon>
                  <ListItemText primary="Send Message" />
                </ListItem>
                <ListItem button onClick={() => { onQuickAction(device, 'shutdown'); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><PowerSettingsNewIcon color="error" /></ListItemIcon>
                  <ListItemText primary="Shutdown" />
                </ListItem>
                <Divider />
                <ListItem button onClick={() => { onQuickAction(device, 'kill_chrome'); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><DeleteIcon color="error" /></ListItemIcon>
                  <ListItemText primary="Kill Chrome" />
                </ListItem>
                <ListItem button onClick={() => { onQuickAction(device, 'block_chrome'); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><BlockIcon color="warning" /></ListItemIcon>
                  <ListItemText primary="Block Chrome" />
                </ListItem>
                <Divider />
                <ListItem button onClick={() => { onDeviceClick(device); setShowActionMenu(false); setAnchorEl(null); }}>
                  <ListItemIcon><SettingsIcon color="action" /></ListItemIcon>
                  <ListItemText primary="Full Details" />
                </ListItem>
              </List>
            </Box>
          </Popover>
        )}
      </CardContent>
    </Card>
  );
};

// Device List Item Component for List View
const DeviceListItem = ({ device, onDeviceClick, onQuickAction, selected, onSelect, isLast }) => {
  return (
    <Box
      sx={{
        display: 'flex',
        alignItems: 'center',
        p: 2,
        borderBottom: isLast ? 'none' : '1px solid',
        borderColor: 'divider',
        cursor: device.isOnline ? 'pointer' : 'not-allowed',
        bgcolor: device.isOnline ? 'background.paper' : 'grey.50',
        opacity: device.isOnline ? 1 : 0.7,
        transition: 'all 0.2s ease',
        '&:hover': device.isOnline ? {
          bgcolor: 'grey.50'
        } : {},
      }}
      onClick={() => device.isOnline && onDeviceClick(device)}
    >
      {/* Selection Checkbox */}
      <Checkbox
        checked={selected}
        onClick={e => { e.stopPropagation(); onSelect(); }}
        disabled={!device.isOnline}
        sx={{ mr: 2 }}
      />

      {/* Device Icon */}
      <Avatar 
        sx={{ 
          bgcolor: device.isOnline ? 'primary.main' : 'grey.500', 
          width: 40, 
          height: 40,
          mr: 2
        }}
      >
        <ComputerIcon />
      </Avatar>

      {/* Device Info */}
      <Box sx={{ flex: 1, minWidth: 0 }}>
        <Typography variant="subtitle1" sx={{ fontWeight: 600 }} noWrap>
          {device.name}
        </Typography>
        <Typography variant="body2" color="text.secondary" noWrap>
          {device.ip} • {device.lab || 'Unknown Lab'}
        </Typography>
      </Box>

      {/* Status */}
      <Chip 
        label={device.isOnline ? 'Online' : 'Offline'} 
        color={device.isOnline ? 'success' : 'error'} 
        size="small"
        sx={{ mr: 2 }}
      />

      {/* Metrics */}
      <Box sx={{ display: 'flex', gap: 1, mr: 2 }}>
        <Chip 
          label={`CPU: ${device.cpu || '--'}%`} 
          color={device.cpu > 80 ? 'error' : device.cpu > 60 ? 'warning' : 'primary'} 
          size="small"
          variant="outlined"
        />
        <Chip 
          label={`RAM: ${device.memory || '--'}%`} 
          color={device.memory > 80 ? 'error' : device.memory > 60 ? 'warning' : 'primary'} 
          size="small"
          variant="outlined"
        />
      </Box>

      {/* Quick Actions */}
      {device.isOnline && (
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Tooltip title="View Screen">
            <IconButton
              size="small"
              color="secondary"
              onClick={(e) => {
                e.stopPropagation();
                onQuickAction(device, 'view_screen');
              }}
            >
              <VisibilityIcon />
            </IconButton>
          </Tooltip>
          <Tooltip title="Lock Screen">
            <IconButton
              size="small"
              color="primary"
              onClick={(e) => {
                e.stopPropagation();
                onQuickAction(device, 'lock');
              }}
            >
              <PowerOffIcon />
            </IconButton>
          </Tooltip>
          <Tooltip title="Show Message">
            <IconButton
              size="small"
              color="info"
              onClick={(e) => {
                e.stopPropagation();
                onQuickAction(device, 'show_message');
              }}
            >
              <MessageIcon />
            </IconButton>
          </Tooltip>
        </Box>
      )}
    </Box>
  );
};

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
            <Grid xs={12} md={6}>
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
            <Grid xs={12} md={6}>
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
              <Grid xs={12} md={3}>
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
              <Grid xs={12} md={3}>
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
              <Grid xs={12} md={3}>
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
              <Grid xs={12} md={3}>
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
                    <Typography variant="body2" color="text.secondary" component="div">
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





function DashboardShell({ onLogout, role }) {
  const { mode, toggleMode } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const [devices, setDevices] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [selected, setSelected] = useState([]);
  const [showBroadcastModal, setShowBroadcastModal] = useState(false);
  const [showScreenSharingModal, setShowScreenSharingModal] = useState(false);
  const [showScreenViewingModal, setShowScreenViewingModal] = useState(false);

  const [showNetworkModal, setShowNetworkModal] = useState(false);
  const [showRecentDevicesModal, setShowRecentDevicesModal] = useState(false);
  const [showReportExportModal, setShowReportExportModal] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const [systemStats, setSystemStats] = useState({
    totalDevices: 0,
    onlineDevices: 0,
    offlineDevices: 0,
    averageCPU: 0,
    averageMemory: 0
  });
  
  // Add missing state variables for DashboardMain
  const [labFilter, setLabFilter] = useState('');
  const [search, setSearch] = useState('');
  const [groupFilter, setGroupFilter] = useState('');
  
  // Exam Mode toggle state
  const [examModeEnabled, setExamModeEnabled] = useState(false);
  const [examModeLoading, setExamModeLoading] = useState(false);

  const [adminIp, setAdminIp] = useState('');
  const [loadingDevices, setLoadingDevices] = useState(true);
  const [deviceError, setDeviceError] = useState('');
  
  // Current page state for navigation
  const [currentPage, setCurrentPage] = useState('dashboard');

  // Smart refresh function - only updates changed data and specific UI components
  const [lastRefreshTime, setLastRefreshTime] = useState(new Date().toISOString());
  const [refreshing, setRefreshing] = useState(false);
  const [refreshProgress, setRefreshProgress] = useState(0);

  useEffect(() => {
    fetch('/api/devices/admin-ip')
      .then(res => res.json())
      .then(data => setAdminIp(data.adminIp))
      .catch(() => setAdminIp('unknown'));
  }, []);

  // Enhanced notification system
  const handleNotification = (type, message, severity = 'info') => {
    const newNotification = {
      id: Date.now(),
      type,
      message,
      severity,
      timestamp: new Date()
    };
    setNotifications(prev => [newNotification, ...prev.slice(0, 4)]);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
      setNotifications(prev => prev.filter(n => n.id !== newNotification.id));
    }, 5000);
  };

  // Robust fetch utility with fallback
  async function robustFetch(url, options = {}) {
    try {
      const res = await fetch(url, options);
      if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);
      return await res.json();
    } catch (err) {
      // If using proxy and it fails, try direct backend URL
      if (url.startsWith('/api/')) {
        try {
          const directUrl = `http://localhost:4000${url}`;
          const res2 = await fetch(directUrl, options);
          if (!res2.ok) throw new Error(`HTTP error! status: ${res2.status}`);
          return await res2.json();
        } catch (err2) {
          console.error('Both proxy and direct fetch failed:', err, err2);
          throw err2;
        }
      } else {
        console.error('Fetch failed:', err);
        throw err;
      }
    }
  }

  // Update fetchDevices to use robustFetch
  async function fetchDevices() {
    setLoadingDevices(true);
    setDeviceError('');
    try {
      const data = await robustFetch('/api/devices');
      setDevices(data);
      const newSystemStats = calculateSystemStats(data);
      setSystemStats(newSystemStats);
    } catch (err) {
      setDeviceError('Failed to load devices. Please check your connection, backend server, and proxy settings.');
      setDevices([]);
      console.error('fetchDevices error:', err);
    } finally {
      setLoadingDevices(false);
    }
  }

  // Update handleSmartRefresh to use robustFetch
  const handleSmartRefresh = async () => {
    try {
      setRefreshing(true);
      setRefreshProgress(0);
      const progressInterval = setInterval(() => {
        setRefreshProgress(prev => Math.min(prev + 10, 90));
      }, 100);
      const refreshData = await robustFetch(`/api/devices/smart-refresh?lastUpdate=${lastRefreshTime}`);
      clearInterval(progressInterval);
      setRefreshProgress(100);
      if (refreshData.success && refreshData.hasChanges) {
        if (refreshData.changedDevices.length > 0) {
          setDevices(prevDevices => {
            const updatedDevices = [...prevDevices];
            refreshData.changedDevices.forEach(changedDevice => {
              const index = updatedDevices.findIndex(d => d._id === changedDevice._id);
              if (index !== -1) {
                updatedDevices[index] = { ...updatedDevices[index], ...changedDevice };
              } else {
                updatedDevices.push(changedDevice);
              }
            });
            return updatedDevices;
          });
        }
        if (refreshData.systemStats) {
          setSystemStats(refreshData.systemStats);
        }
        if (refreshData.recentLogs && refreshData.recentLogs.length > 0) {
          refreshData.recentLogs.forEach(log => {
            if (log.type === 'warning' || log.type === 'error') {
              handleNotification('warning', log.message, log.type);
            }
          });
        }
        setLastRefreshTime(refreshData.serverTime);
        let notificationMessage = '';
        if (refreshData.changedDevices.length > 0) {
          const onlineCount = refreshData.changedDevices.filter(d => d.isOnline).length;
          const offlineCount = refreshData.changedDevices.length - onlineCount;
          notificationMessage = `Updated ${refreshData.changedDevices.length} devices`;
          if (onlineCount > 0) notificationMessage += ` (${onlineCount} online)`;
          if (offlineCount > 0) notificationMessage += ` (${offlineCount} offline)`;
        } else {
          notificationMessage = 'System stats updated';
        }
        if (refreshData.recentLogs && refreshData.recentLogs.length > 0) {
          notificationMessage += ` • ${refreshData.recentLogs.length} new events`;
        }
        handleNotification('success', notificationMessage, 'success');
      } else {
        handleNotification('info', 'No changes detected', 'info');
      }
    } catch (error) {
      handleNotification('error', 'Failed to refresh data. Please check your connection, backend server, and proxy settings.', 'error');
      console.error('handleSmartRefresh error:', error);
    } finally {
      setRefreshing(false);
      setRefreshProgress(0);
    }
  };

  // Generate comprehensive report
  const generateReport = async () => {
    setShowReportExportModal(true);
  };

  // Bulk process operations
  const bulkKillProcess = async (processName) => {
    try {
      const response = await fetch('/api/devices/broadcast/kill_process', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ process_name: processName })
      });
      
      if (response.ok) {
        const data = await response.json();
        handleNotification('success', `Kill ${processName} command sent to ${data.count} devices`, 'success');
      } else {
        handleNotification('error', `Failed to send kill ${processName} command`, 'error');
      }
    } catch (error) {
      handleNotification('error', `Error sending kill ${processName} command`, 'error');
    }
  };

  const bulkBlockProcess = async (processName) => {
    try {
      const response = await fetch('/api/devices/broadcast/block_process', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ process_name: processName })
      });
      
      if (response.ok) {
        const data = await response.json();
        handleNotification('success', `Block ${processName} command sent to ${data.count} devices`, 'success');
      } else {
        handleNotification('error', `Failed to send block ${processName} command`, 'error');
      }
    } catch (error) {
      handleNotification('error', `Error sending block ${processName} command`, 'error');
    }
  };

  const handleUnblockAllWebsites = async () => {
    try {
      const onlineDevices = devices.filter(d => d.isOnline);
      if (onlineDevices.length === 0) {
        handleNotification('error', 'No online devices to unblock websites on', 'error');
        return;
      }

      const response = await fetch('/api/devices/broadcast/unblock_websites', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });

      if (response.ok) {
        handleNotification('success', `Unblocked all websites on ${onlineDevices.length} devices`, 'success');
      } else {
        handleNotification('error', 'Failed to unblock websites', 'error');
      }
    } catch (error) {
      handleNotification('error', `Error unblocking websites: ${error.message}`, 'error');
    }
  };

  const handleBlockAllWebsites = async () => {
    try {
      const onlineDevices = devices.filter(d => d.isOnline);
      if (onlineDevices.length === 0) {
        handleNotification('error', 'No online devices to block websites on', 'error');
        return;
      }

      const commonWebsites = [
        'facebook.com',
        'youtube.com', 
        'twitter.com',
        'instagram.com',
        'tiktok.com',
        'snapchat.com',
        'reddit.com',
        'discord.com',
        'telegram.org',
        'whatsapp.com'
      ];

      const response = await fetch('/api/devices/broadcast/block_websites', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ blocklist: commonWebsites })
      });

      if (response.ok) {
        handleNotification('success', `Blocked ${commonWebsites.length} common websites on ${onlineDevices.length} devices`, 'success');
      } else {
        handleNotification('error', 'Failed to block websites', 'error');
      }
    } catch (error) {
      handleNotification('error', `Error blocking websites: ${error.message}`, 'error');
    }
  };

  const handleTakeScreenshotsAll = async () => {
    try {
      const onlineDevices = devices.filter(d => d.isOnline);
      if (onlineDevices.length === 0) {
        handleNotification('error', 'No online devices to take screenshots from', 'error');
        return;
      }

      const response = await fetch('/api/devices/broadcast/take_screenshots', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({})
      });

      if (response.ok) {
        const data = await response.json();
        handleNotification('success', `Taking screenshots on ${data.count} devices`, 'success');
      } else {
        handleNotification('error', 'Failed to take screenshots', 'error');
      }
    } catch (error) {
      handleNotification('error', `Error taking screenshots: ${error.message}`, 'error');
    }
  };

  const handleSendMessageAll = async () => {
    try {
      const onlineDevices = devices.filter(d => d.isOnline);
      if (onlineDevices.length === 0) {
        handleNotification('error', 'No online devices to send message to', 'error');
        return;
      }

      const message = prompt('Enter message to send to all devices:');
      if (!message) return;

      const title = prompt('Enter message title (optional):') || 'Lab Monitor Message';

      const response = await fetch('/api/devices/broadcast/send_message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, title })
      });

      if (response.ok) {
        const data = await response.json();
        handleNotification('success', `Message sent to ${data.count} devices`, 'success');
      } else {
        handleNotification('error', 'Failed to send message', 'error');
      }
    } catch (error) {
      handleNotification('error', `Error sending message: ${error.message}`, 'error');
    }
  };

  // Exam Mode toggle functions
  const toggleExamMode = async (enabled) => {
    setExamModeLoading(true);
    try {
      const response = await fetch('/api/exam/toggle', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          enabled,
          examName: enabled ? 'Lab Exam Mode' : '',
          instructor: 'Lab Assistant',
          course: 'General'
        })
      });
      
      if (response.ok) {
        const data = await response.json();
        setExamModeEnabled(enabled);
        handleNotification(
          'success', 
          `Exam Mode ${enabled ? 'ENABLED' : 'DISABLED'} on ${data.results.filter(r => r.success).length} devices`, 
          'success'
        );
      } else {
        handleNotification('error', `Failed to ${enabled ? 'enable' : 'disable'} Exam Mode`, 'error');
      }
    } catch {
      handleNotification('error', `Error toggling Exam Mode`, 'error');
    } finally {
      setExamModeLoading(false);
    }
  };



  // Enhanced data fetching
  useEffect(() => {
    fetchDevices();
    checkExamModeStatus();
    const deviceInterval = setInterval(async () => {
      try {
        const refreshData = await robustFetch(`/api/devices/smart-refresh?lastUpdate=${lastRefreshTime}`);
        if (refreshData.success && refreshData.hasChanges) {
          if (refreshData.changedDevices.length > 0) {
            setDevices(prevDevices => {
              const updatedDevices = [...prevDevices];
              refreshData.changedDevices.forEach(changedDevice => {
                const index = updatedDevices.findIndex(d => d._id === changedDevice._id);
                if (index !== -1) {
                  updatedDevices[index] = { ...updatedDevices[index], ...changedDevice };
                } else {
                  updatedDevices.push(changedDevice);
                }
              });
              return updatedDevices;
            });
          }
          if (refreshData.systemStats) {
            setSystemStats(refreshData.systemStats);
          }
          setLastRefreshTime(refreshData.serverTime);
        }
      } catch (error) {
        console.error('Auto-refresh error:', error);
      }
    }, 5000);
    const alertInterval = setInterval(pollAlerts, 10000);
    const examStatusInterval = setInterval(checkExamModeStatus, 5000);
    return () => {
      clearInterval(deviceInterval);
      clearInterval(alertInterval);
      clearInterval(examStatusInterval);
    };
  }, [lastRefreshTime]);

  // Enhanced command handling
  const handleBroadcastSend = async (command, msg) => {
    try {
      const response = await fetch('/api/devices/broadcast', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command, message: msg })
      });
      
      if (response.ok) {
        handleNotification('success', 'Broadcast command sent successfully!', 'success');

      }
    } catch {
      handleNotification('error', 'Failed to send broadcast command', 'error');
    }
  };

  const handleLock = (device) => {
    onSendCommand(device, 'lock');
    handleNotification('info', `Locked ${device.name}`, 'info');
  };

  const handleBlock = (device) => {
    setSelectedDevice(device);
    handleNotification('info', `Opening block settings for ${device.name}`, 'info');
  };



  const handleUpdateBlocklist = async (device, blocklist) => {
    try {
      const response = await fetch(`/api/devices/${device._id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ blocklist })
      });
      
      if (response.ok) {
        const updatedDevice = await response.json();
        handleNotification('success', `Blocklist updated for ${device.name}`, 'success');
        // Refresh devices
        const res = await fetch('/api/devices');
        const data = await res.json();
        setDevices(data);
      } else {
        handleNotification('error', `Failed to update blocklist for ${device.name}`, 'error');
      }
    } catch (error) {
      handleNotification('error', `Error updating blocklist for ${device.name}`, 'error');
    }
  };

  const handleUpdateProcList = async (device, procList) => {
    try {
      // Update device process list in backend
      const response = await fetch(`/api/devices/${device._id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ procList })
      });
      
      if (response.ok) {
        // Send block_processes command to device
        await onSendCommand(device, 'block_processes', { proc_list: procList });
        handleNotification('success', `Updated process list for ${device.name}`, 'success');
      } else {
        handleNotification('error', `Failed to update process list for ${device.name}`, 'error');
      }
    } catch (error) {
      handleNotification('error', `Error updating process list for ${device.name}`, 'error');
    }
  };

  const handleSelect = (id) => {
    setSelected(prev => prev.includes(id) ? prev.filter(d => d !== id) : [...prev, id]);
  };

  const handleSelectAll = () => {
    const onlineDevices = devices.filter(d => d.isOnline).map(d => d._id);
    setSelected(prev => prev.length === onlineDevices.length ? [] : onlineDevices);
  };



  // Enhanced quick action handling with logging and robust process name matching
  const handleDeviceQuickAction = async (device, action) => {
    if (!device.isOnline) {
      handleNotification('error', `${device.name} is offline`, 'error');
      return;
    }

    try {
      let endpoint = '';
      let params = {};
      let processName = '';
      switch (action) {
        case 'lock':
          endpoint = 'lock';
          break;
        case 'shutdown':
          endpoint = 'shutdown';
          break;
        case 'kill_chrome':
          processName = (device.processes || []).find(p => p.name && p.name.toLowerCase().includes('chrome'))?.name || 'chrome';
          endpoint = 'kill_process';
          params = { process_name: processName };
          break;
        case 'block_chrome':
          processName = (device.processes || []).find(p => p.name && p.name.toLowerCase().includes('chrome'))?.name || 'chrome';
          endpoint = 'block_process';
          params = { process_name: processName };
          break;
        case 'kill_telegram':
          processName = (device.processes || []).find(p => p.name && p.name.toLowerCase().includes('telegram'))?.name || 'telegram';
          endpoint = 'kill_process';
          params = { process_name: processName };
          break;
        case 'block_telegram':
          processName = (device.processes || []).find(p => p.name && p.name.toLowerCase().includes('telegram'))?.name || 'telegram';
          endpoint = 'block_process';
          params = { process_name: processName };
          break;
        case 'kill_discord':
          processName = (device.processes || []).find(p => p.name && p.name.toLowerCase().includes('discord'))?.name || 'discord';
          endpoint = 'kill_process';
          params = { process_name: processName };
          break;
        case 'block_discord':
          processName = (device.processes || []).find(p => p.name && p.name.toLowerCase().includes('discord'))?.name || 'discord';
          endpoint = 'block_process';
          params = { process_name: processName };
          break;
        case 'show_message': {
          const message = prompt('Enter message to show on device:');
          if (message) {
            endpoint = 'show_message';
            params = { message };
          } else {
            return;
          }
          break;
        }
        case 'view_screen':
          setSelectedDevice(device);
          setShowScreenViewingModal(true);
          return; // Don't send command, just open modal
        default:
          return;
      }
      await onSendCommand(device, endpoint, params);
      handleNotification('success', `${action.replace('_', ' ')} executed on ${device.name}`, 'success');
    } catch (err) {
      console.error('Quick action error:', err);
      handleNotification('error', `Failed to execute ${action} on ${device.name}`, 'error');
    }
  };

  const onSendCommand = async (device, command, params) => {
    try {
      const response = await fetch(`/api/devices/${device._id}/${command}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params)
      });
      
      if (response.ok) {
        handleNotification('success', `${command} executed on ${device.name}`, 'success');
      } else {
        handleNotification('error', `Failed to execute ${command} on ${device.name}`, 'error');
      }
    } catch {
      handleNotification('error', `Error executing ${command} on ${device.name}`, 'error');
    }
  };

  const onAssignGroup = async (device, group) => {
    try {
      const response = await fetch(`/api/devices/${device._id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ group })
      });
      
      if (response.ok) {
        handleNotification('success', `Assigned ${device.name} to ${group}`, 'success');
        // Refresh devices
        const res = await fetch('/api/devices');
        const data = await res.json();
        setDevices(data);
      }
    } catch {
      handleNotification('error', `Failed to assign group to ${device.name}`, 'error');
    }
  };



  const handleStartScreenSharing = async (sourceDeviceId, targetDeviceIds, shareType) => {
    try {
      const response = await fetch('/api/screen-sharing/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sourceDeviceId, targetDeviceIds, shareType })
      });
      
      if (response.ok) {

        handleNotification('success', 'Screen sharing started!', 'success');
      }
    } catch {
      handleNotification('error', 'Failed to start screen sharing', 'error');
    }
  };

  const handleStopScreenSharing = async () => {
    try {
      const response = await fetch('/api/screen-sharing/stop', {
        method: 'POST'
      });
      
      if (response.ok) {

        handleNotification('success', 'Screen sharing stopped!', 'success');
      }
    } catch {
      handleNotification('error', 'Failed to stop screen sharing', 'error');
    }
  };



  const connectedDevices = devices.filter(d => d.isOnline);
  const allSelected = selected.length === connectedDevices.length && connectedDevices.length > 0;

  // Calculate system statistics
  function calculateSystemStats(devices) {
    const total = devices.length;
    const online = devices.filter(d => d.isOnline).length;
    const offline = total - online;
    const onlineDevices = devices.filter(d => d.isOnline);
    const avgCPU = onlineDevices.length > 0 ? onlineDevices.reduce((sum, d) => sum + (d.cpu || 0), 0) / onlineDevices.length : 0;
    const avgMemory = onlineDevices.length > 0 ? onlineDevices.reduce((sum, d) => sum + (d.memory || 0), 0) / onlineDevices.length : 0;
    const avgDiskUsage = onlineDevices.length > 0 ? onlineDevices.reduce((sum, d) => sum + (d.diskUsage || 0), 0) / onlineDevices.length : 0;
    return {
      totalDevices: total,
      onlineDevices: online,
      offlineDevices: offline,
      averageCPU: Math.round(avgCPU),
      averageMemory: Math.round(avgMemory),
      averageDiskUsage: Math.round(avgDiskUsage)
    };
  }

  // Check exam mode status
  async function checkExamModeStatus() {
    try {
      const response = await robustFetch('/api/exam/status');
      if (response && response.status) {
        setExamModeEnabled(response.status.examModeEnabled);
      }
    } catch (err) {
      console.error('Error checking exam mode status', err);
    }
  }

  // Poll alerts function
  async function pollAlerts() {
    try {
      const response = await robustFetch('/api/devices/stats');
      // Handle alerts if needed - you can add alert processing logic here
    } catch (err) {
      console.error('Error polling alerts', err);
    }
  }

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: mode === 'dark' ? 'linear-gradient(135deg, #181c24 0%, #23293a 100%)' : 'background.default', color: 'text.primary', transition: 'background 0.3s' }}>
      {/* Enhanced Sidebar with dark mode support */}
      <Box
        sx={{
          width: 280,
          bgcolor: mode === 'dark' ? 'background.paper' : 'white',
          boxShadow: 3,
          display: 'flex',
          flexDirection: 'column',
          position: 'fixed',
          height: '100vh',
          zIndex: 1200,
          borderRight: '1px solid',
          borderColor: 'divider',
          transition: 'background 0.3s',
        }}
      >
        {/* Logo and Header */}
        <Box sx={{ p: 3, borderBottom: '1px solid', borderColor: 'divider', bgcolor: mode === 'dark' ? 'primary.dark' : 'primary.main', color: 'white' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <ComputerIcon sx={{ fontSize: 32 }} />
            <Box>
              <Typography variant="h5" sx={{ fontWeight: 700 }}>
                LabMonitor
              </Typography>
              <Typography variant="body2" sx={{ opacity: 0.8 }}>
                {role === 'admin' ? 'Administrator' : 'Lab Assistant'}
              </Typography>
            </Box>
          </Box>
        </Box>

        {/* Navigation Menu */}
        <Box sx={{ flex: 1, p: 2 }}>
          <List>
            <Tooltip title="Dashboard" arrow>
              <ListItem 
                sx={{ 
                  borderRadius: 2, 
                  mb: 1, 
                  bgcolor: currentPage === 'dashboard' ? (mode === 'dark' ? 'primary.dark' : 'primary.light') : 'transparent',
                  color: currentPage === 'dashboard' ? 'white' : 'inherit',
                  cursor: 'pointer', 
                  boxShadow: currentPage === 'dashboard' ? (mode === 'dark' ? 2 : 0) : 0,
                  '&:hover': { bgcolor: mode === 'dark' ? 'grey.900' : 'grey.100' }
                }}
                onClick={() => setCurrentPage('dashboard')}
              >
                <ListItemIcon sx={{ color: currentPage === 'dashboard' ? 'white' : 'inherit' }}>
                  <DashboardIcon />
                </ListItemIcon>
                <ListItemText primary="Dashboard" />
              </ListItem>
            </Tooltip>
            <Tooltip title="Settings" arrow>
              <ListItem 
                sx={{ 
                  borderRadius: 2, 
                  mb: 1, 
                  bgcolor: currentPage === 'settings' ? (mode === 'dark' ? 'primary.dark' : 'primary.light') : 'transparent',
                  color: currentPage === 'settings' ? 'white' : 'inherit',
                  cursor: 'pointer',
                  '&:hover': { bgcolor: mode === 'dark' ? 'grey.900' : 'grey.100' }
                }}
                onClick={() => setCurrentPage('settings')}
              >
                <ListItemIcon sx={{ color: currentPage === 'settings' ? 'white' : 'inherit' }}>
                  <SettingsIcon />
                </ListItemIcon>
                <ListItemText primary="Settings" />
              </ListItem>
            </Tooltip>
            <Tooltip title="Activity Log" arrow>
              <ListItem 
                sx={{ 
                  borderRadius: 2, 
                  mb: 1, 
                  bgcolor: currentPage === 'activity-log' ? (mode === 'dark' ? 'primary.dark' : 'primary.light') : 'transparent',
                  color: currentPage === 'activity-log' ? 'white' : 'inherit',
                  cursor: 'pointer',
                  '&:hover': { bgcolor: mode === 'dark' ? 'grey.900' : 'grey.100' }
                }}
                onClick={() => setCurrentPage('activity-log')}
              >
                <ListItemIcon sx={{ color: currentPage === 'activity-log' ? 'white' : 'inherit' }}>
                  <HistoryIcon />
                </ListItemIcon>
                <ListItemText primary="Activity Log" />
              </ListItem>
            </Tooltip>
            <Tooltip title="Reports" arrow>
              <ListItem 
                sx={{ 
                  borderRadius: 2, 
                  mb: 1, 
                  bgcolor: currentPage === 'reports' ? (mode === 'dark' ? 'primary.dark' : 'primary.light') : 'transparent',
                  color: currentPage === 'reports' ? 'white' : 'inherit',
                  cursor: 'pointer',
                  '&:hover': { bgcolor: mode === 'dark' ? 'grey.900' : 'grey.100' }
                }}
                onClick={() => setCurrentPage('reports')}
              >
                <ListItemIcon sx={{ color: currentPage === 'reports' ? 'white' : 'inherit' }}>
                  <AssessmentIcon />
                </ListItemIcon>
                <ListItemText primary="Reports" />
              </ListItem>
            </Tooltip>
          </List>
        </Box>

        {/* User Profile Section */}
        <Box sx={{ p: 2, borderTop: '1px solid', borderColor: 'divider', bgcolor: mode === 'dark' ? 'grey.900' : 'grey.50' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
            <Avatar sx={{ bgcolor: 'primary.main' }}><PersonIcon /></Avatar>
            <Box>
              <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>{role === 'admin' ? 'Admin User' : 'Lab Assistant'}</Typography>
              <Typography variant="caption" color="text.secondary">{role === 'admin' ? 'Full Access' : 'Limited Access'}</Typography>
            </Box>
          </Box>
          <Button 
            fullWidth 
            variant="contained" 
            onClick={onLogout} 
            startIcon={<LogoutIcon />} 
            sx={{ 
              borderRadius: 2,
              bgcolor: mode === 'dark' ? 'error.dark' : 'error.main',
              color: 'white',
              fontWeight: 600,
              py: 1.5,
              transition: 'all 0.3s ease',
              '&:hover': {
                bgcolor: mode === 'dark' ? 'error.main' : 'error.dark',
                transform: 'translateY(-1px)',
                boxShadow: mode === 'dark' 
                  ? '0 4px 12px rgba(244, 67, 54, 0.4)' 
                  : '0 4px 12px rgba(244, 67, 54, 0.3)',
              },
              '&:active': {
                transform: 'translateY(0)',
              }
            }}
          >
            Logout
          </Button>
        </Box>
      </Box>

      {/* Main Content Area */}
      <Box sx={{ flex: 1, ml: '280px', display: 'flex', flexDirection: 'column', bgcolor: 'background.default', minHeight: '100vh', transition: 'background 0.3s' }}>
        {/* Enhanced Top Bar with Dark Mode Toggle */}
        <Box sx={{ bgcolor: 'background.paper', borderBottom: '1px solid', borderColor: 'divider', p: 2, display: 'flex', alignItems: 'center', justifyContent: 'space-between', boxShadow: 1, transition: 'background 0.3s' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 3 }}>
            <Typography variant="h4" sx={{ fontWeight: 700, color: 'primary.main' }}>Lab Monitoring Dashboard</Typography>
            {/* Mode Toggle */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <IconButton sx={{ ml: 1 }} onClick={toggleMode} color="inherit">
                {mode === 'dark' ? <Brightness7Icon /> : <Brightness4Icon />}
              </IconButton>
              <Typography variant="body2" color="text.secondary" component="div">{mode === 'dark' ? 'Dark Mode' : 'Light Mode'}</Typography>
            </Box>
          </Box>
          {/* Quick Actions */}
          <Box sx={{ display: 'flex', gap: 2 }}>
            {/* Refresh Button with Smart Refresh Indicator */}
            <Button
              variant="outlined"
              color="primary"
              startIcon={refreshing ? <CircularProgress size={16} color="inherit" /> : <RefreshIcon />}
              onClick={handleSmartRefresh}
              disabled={refreshing || loadingDevices}
              sx={{ 
                borderRadius: 2,
                position: 'relative',
                overflow: 'hidden',
                '&::after': refreshing ? {
                  content: '""',
                  position: 'absolute',
                  bottom: 0,
                  left: 0,
                  height: 2,
                  width: `${refreshProgress}%`,
                  backgroundColor: 'primary.main',
                  transition: 'width 0.3s ease'
                } : {}
              }}
            >
              {refreshing ? 'Refreshing...' : 'Refresh'}
            </Button>
            
            {/* Refresh Progress Indicator */}
            {refreshing && (
              <Box sx={{ 
                position: 'fixed', 
                top: 0, 
                left: 0, 
                right: 0, 
                zIndex: 9999,
                height: 3,
                bgcolor: 'grey.200'
              }}>
                <Box sx={{
                  height: '100%',
                  bgcolor: 'primary.main',
                  width: `${refreshProgress}%`,
                  transition: 'width 0.3s ease',
                  boxShadow: '0 0 10px rgba(25, 118, 210, 0.5)'
                }} />
              </Box>
            )}
            <Typography variant="caption" color="text.secondary" sx={{ ml: 1, alignSelf: 'center' }}>
              Auto-refresh every 5s
            </Typography>
            <Button
              variant="outlined"
              color="primary"
              startIcon={<RecentIcon />}
              onClick={() => setShowRecentDevicesModal(true)}
              sx={{ borderRadius: 2 }}
            >
              Device Status
            </Button>
            <Button
              variant="outlined"
              color="primary"
              startIcon={<DownloadIcon />}
              onClick={generateReport}
              sx={{ borderRadius: 2 }}
            >
              Export Report
            </Button>
          </Box>
        </Box>

        {/* Enhanced System Overview */}
        <Box sx={{ p: 3, bgcolor: 'background.paper', borderBottom: '1px solid', borderColor: 'divider', transition: 'background 0.3s' }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Typography variant="h6" sx={{ fontWeight: 600, color: 'primary.main' }}>
              📊 System Overview
            </Typography>
            <Button
              variant="outlined"
              size="small"
              startIcon={<RecentIcon />}
              onClick={() => setShowRecentDevicesModal(true)}
              sx={{ borderRadius: 2 }}
            >
              View All Devices
            </Button>
          </Box>
          <Grid container spacing={3}>
            <Grid xs={12} sm={6} md={3}>
              <Card 
                sx={{ 
                  bgcolor: 'primary.main', 
                  color: 'primary.contrastText', 
                  borderRadius: 4, 
                  boxShadow: 6, 
                  transition: 'background 0.3s',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-2px)',
                    boxShadow: 8
                  }
                }}
                onClick={() => setShowRecentDevicesModal(true)}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <ComputerIcon sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>{systemStats.totalDevices}</Typography>
                  <Typography variant="body2">Total Devices</Typography>
                  <Typography variant="caption" sx={{ opacity: 0.8, mt: 1, display: 'block' }}>
                    Click to view details
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Card 
                sx={{ 
                  bgcolor: 'success.main', 
                  color: 'success.contrastText', 
                  borderRadius: 4, 
                  boxShadow: 6, 
                  transition: 'background 0.3s',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-2px)',
                    boxShadow: 8
                  }
                }}
                onClick={() => setShowRecentDevicesModal(true)}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <CheckCircleIcon sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>{systemStats.onlineDevices}</Typography>
                  <Typography variant="body2">Online Devices</Typography>
                  <Typography variant="caption" sx={{ opacity: 0.8, mt: 1, display: 'block' }}>
                    Click to view details
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Card sx={{ bgcolor: systemStats.averageCPU > 80 ? 'error.main' : 'warning.main', color: 'background.paper', borderRadius: 4, boxShadow: 6, transition: 'background 0.3s' }}>
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <SpeedIcon sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>{systemStats.averageCPU}%</Typography>
                  <Typography variant="body2">Avg CPU Usage</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Card sx={{ bgcolor: systemStats.averageMemory > 80 ? 'error.main' : 'info.main', color: 'background.paper', borderRadius: 4, boxShadow: 6, transition: 'background 0.3s' }}>
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <DataUsageIcon sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>{systemStats.averageMemory}%</Typography>
                  <Typography variant="body2">Avg Memory Usage</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Card sx={{ bgcolor: systemStats.averageDiskUsage > 80 ? 'error.main' : 'primary.main', color: 'background.paper', borderRadius: 4, boxShadow: 6, transition: 'background 0.3s' }}>
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <StorageIcon sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>{systemStats.averageDiskUsage}%</Typography>
                  <Typography variant="body2">Avg Disk Usage</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Card 
                sx={{ 
                  bgcolor: systemStats.offlineDevices > 0 ? 'error.main' : 'success.main', 
                  color: 'background.paper', 
                  borderRadius: 4, 
                  boxShadow: 6, 
                  transition: 'background 0.3s',
                  cursor: 'pointer',
                  '&:hover': {
                    transform: 'translateY(-2px)',
                    boxShadow: 8
                  }
                }}
                onClick={() => setShowRecentDevicesModal(true)}
              >
                <CardContent sx={{ textAlign: 'center', p: 3 }}>
                  <OfflineIcon sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h4" sx={{ fontWeight: 700 }}>{systemStats.offlineDevices}</Typography>
                  <Typography variant="body2">Offline Devices</Typography>
                  <Typography variant="caption" sx={{ opacity: 0.8, mt: 1, display: 'block' }}>
                    Click to view details
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </Box>

        {/* Exam Mode Toggle Section */}
        <Box sx={{ p: 3, bgcolor: examModeEnabled ? 'error.dark' : 'success.dark', borderBottom: '1px solid', borderColor: 'divider', transition: 'background 0.3s' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 2 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <SchoolIcon sx={{ fontSize: 32, color: 'background.paper' }} />
              <Box>
                <Typography variant="h6" sx={{ fontWeight: 600, color: 'background.paper' }}>{examModeEnabled ? '🔒 EXAM MODE ACTIVE' : '✅ Normal Mode'}</Typography>
                <Typography variant="body2" color="background.paper">
                  {examModeEnabled ? 'All devices are locked down with exam restrictions' : 'Devices are running normally without restrictions'}
                </Typography>
              </Box>
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Typography variant="body2" color="background.paper">{examModeEnabled ? 'Disable Exam Mode' : 'Enable Exam Mode'}</Typography>
              <Switch checked={examModeEnabled} onChange={(e) => toggleExamMode(e.target.checked)} disabled={examModeLoading} color="error" sx={{ '& .MuiSwitch-switchBase.Mui-checked': { color: 'error.main' }, '& .MuiSwitch-switchBase.Mui-checked + .MuiSwitch-track': { backgroundColor: 'error.main' } }} />
              {examModeLoading && (<CircularProgress size={20} color="error" />)}
            </Box>
          </Box>
          {examModeEnabled && (
            <Alert severity="warning" sx={{ mt: 2, bgcolor: 'error.light', color: 'background.paper' }}>
              <AlertTitle>Exam Mode Active</AlertTitle>
              The following restrictions are currently applied to all devices:
              <ul style={{ margin: '8px 0', paddingLeft: '20px' }}>
                <li>Internet access blocked</li>
                <li>USB devices blocked</li>
                <li>Printing disabled</li>
                <li>Task Manager disabled</li>
                <li>Alt+Tab switching disabled</li>
                <li>User logout prevented</li>
                <li>Screenshots prevented</li>
                <li>Right-click context menu disabled</li>
              </ul>
            </Alert>
          )}
        </Box>

        {/* Enhanced Quick Actions Panel */}
        <Box sx={{ p: 3, bgcolor: 'background.paper', borderBottom: '1px solid', borderColor: 'divider', transition: 'background 0.3s' }}>
          <Typography variant="h6" sx={{ mb: 3, fontWeight: 600, color: 'primary.main' }}>
            ⚡ Quick Actions
          </Typography>
          <Grid container spacing={2}>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="error" startIcon={<DeleteIcon />} onClick={() => bulkKillProcess('chrome')} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Kill Chrome (All)</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="warning" startIcon={<BlockIcon />} onClick={() => bulkBlockProcess('chrome')} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Block Chrome (All)</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="error" startIcon={<DeleteIcon />} onClick={() => bulkKillProcess('telegram')} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Kill Telegram (All)</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="warning" startIcon={<BlockIcon />} onClick={() => bulkBlockProcess('telegram')} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Block Telegram (All)</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="success" startIcon={<CheckCircleIcon />} onClick={handleUnblockAllWebsites} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Unblock All Websites</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="warning" startIcon={<BlockIcon />} onClick={handleBlockAllWebsites} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Block Common Websites</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="info" startIcon={<PhotoCameraIcon />} onClick={handleTakeScreenshotsAll} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Take Screenshots (All)</Button>
            </Grid>
            <Grid xs={12} sm={6} md={3}>
              <Button fullWidth variant="contained" color="secondary" startIcon={<MessageIcon />} onClick={handleSendMessageAll} sx={{ borderRadius: 2, py: 2, boxShadow: 2, '&:hover': { boxShadow: 4 } }}>Send Message (All)</Button>
            </Grid>
          </Grid>
        </Box>

        {/* Enhanced Notifications */}
        {notifications.length > 0 && (
          <Box sx={{ p: 2, bgcolor: 'white', borderBottom: '1px solid #e0e0e0' }}>
            <Typography variant="h6" sx={{ mb: 2, fontWeight: 600, color: 'primary.main' }}>
              🔔 Recent Notifications
            </Typography>
            
            <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
              {notifications.map(notification => (
                <Chip
                  key={notification.id}
                  label={notification.message}
                  color={notification.severity}
                  variant="outlined"
                  icon={notification.severity === 'success' ? <CheckCircleIcon /> : 
                        notification.severity === 'error' ? <ErrorIcon /> :
                        notification.severity === 'warning' ? <WarningIcon /> : <InfoIcon />}
                  sx={{ borderRadius: 2 }}
                />
              ))}
            </Box>
          </Box>
        )}



        {/* Main Dashboard Content */}
        <Box sx={{ flex: 1, p: 3 }}>
          {currentPage === 'dashboard' && (
            loadingDevices ? (
              <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '60vh' }}>
                <CircularProgress size={60} color="primary" />
              </Box>
            ) : deviceError ? (
              <Box sx={{ textAlign: 'center', mt: 8, color: 'error.main' }}>
                <ErrorIcon sx={{ fontSize: 48, mb: 2 }} />
                <Typography variant="h6">{deviceError}</Typography>
              </Box>
            ) : (
              <DashboardMain
                devices={devices}
                onDeviceClick={setSelectedDevice}
                onLock={handleLock}
                onBlock={handleBlock}
                selected={selected}
                onSelect={handleSelect}
                onSelectAll={handleSelectAll}
                allSelected={allSelected}
                labFilter={labFilter}
                setLabFilter={setLabFilter}
                search={search}
                setSearch={setSearch}
                groupFilter={groupFilter}
                setGroupFilter={setGroupFilter}
                onAssignGroup={onAssignGroup}
                onQuickAction={handleDeviceQuickAction}
              />
            )
          )}
          {currentPage === 'activity-log' && <LogsPage />}
          {currentPage === 'settings' && <SettingsPage />}
          {currentPage === 'reports' && <div>Reports Page - Coming Soon</div>}
        </Box>
      </Box>

      {/* Enhanced Modals */}
      {selectedDevice && (
        <DeviceDetailsModal
          open={!!selectedDevice}
          onClose={() => setSelectedDevice(null)}
          device={selectedDevice}
          onLock={handleLock}
          onBlock={handleBlock}
          onUpdateBlocklist={handleUpdateBlocklist}
          onUpdateProcList={handleUpdateProcList}
          onSendCommand={onSendCommand}
        />
      )}

      <BroadcastMessageModal
        open={showBroadcastModal}
        onClose={() => setShowBroadcastModal(false)}
        onSend={handleBroadcastSend}
      />

      <ScreenSharingModal
        open={showScreenSharingModal}
        onClose={() => setShowScreenSharingModal(false)}
        devices={devices.filter(d => d.isOnline)}
        onStartSharing={handleStartScreenSharing}
        onStopSharing={handleStopScreenSharing}
      />

      <ScreenViewingModal
        open={showScreenViewingModal}
        onClose={() => setShowScreenViewingModal(false)}
        device={selectedDevice}
      />

      <NetworkMonitoringModal
        open={showNetworkModal}
        onClose={() => setShowNetworkModal(false)}
        devices={devices.filter(d => d.isOnline)}
      />

      <RecentDevicesModal
        open={showRecentDevicesModal}
        onClose={() => setShowRecentDevicesModal(false)}
        devices={devices}
      />

      <ReportExportModal
        open={showReportExportModal}
        onClose={() => setShowReportExportModal(false)}
        onNotification={handleNotification}
      />
    </Box>
  );
}

export default DashboardShell; 