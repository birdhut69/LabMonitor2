import * as XLSX from 'xlsx';
import jsPDF from 'jspdf';
import html2canvas from 'html2canvas';
import { saveAs } from 'file-saver';

class ReportService {
  constructor() {
    this.reportTypes = {
      EXCEL: 'excel',
      PDF: 'pdf',
      CSV: 'csv',
      JSON: 'json'
    };
  }

  // Generate comprehensive report data
  async generateReportData() {
    try {
      const [devices, logs, statistics] = await Promise.all([
        fetch('/api/devices').then(res => res.json()),
        fetch('/api/logs?limit=1000').then(res => res.json()),
        fetch('/api/devices/statistics').then(res => res.json())
      ]);

      return {
        timestamp: new Date().toISOString(),
        devices,
        logs,
        statistics,
        summary: {
          totalDevices: devices.length,
          onlineDevices: devices.filter(d => d.isOnline).length,
          offlineDevices: devices.filter(d => !d.isOnline).length,
          totalLogs: logs.length,
          averageCPU: statistics.averageCPU || 0,
          averageMemory: statistics.averageMemory || 0,
          labs: statistics.labs || {}
        }
      };
    } catch (error) {
      console.error('Error generating report data:', error);
      throw error;
    }
  }

  // Export to Excel
  async exportToExcel(data) {
    const workbook = XLSX.utils.book_new();

    // Devices Sheet
    const devicesData = data.devices.map(device => ({
      'Device Name': device.name,
      'IP Address': device.ip,
      'Lab': device.lab || 'Unknown',
      'Status': device.isOnline ? 'Online' : 'Offline',
      'CPU Usage (%)': device.cpu || 0,
      'Memory Usage (%)': device.memory || 0,
      'Disk Usage (%)': device.diskUsage || 0,
      'Uptime (hours)': device.uptime ? Math.floor(device.uptime / 3600) : 0,
      'Process Count': device.processes ? device.processes.length : 0,
      'Last Seen': device.lastSeen ? new Date(device.lastSeen).toLocaleString() : 'Never',
      'Blocked Websites': device.blocklist ? device.blocklist.length : 0,
      'Blocked Processes': device.procList ? device.procList.length : 0,
      'Exam Mode': device.examMode ? 'Yes' : 'No'
    }));

    const devicesSheet = XLSX.utils.json_to_sheet(devicesData);
    XLSX.utils.book_append_sheet(workbook, devicesSheet, 'Devices');

    // Logs Sheet
    const logsData = data.logs.map(log => ({
      'Timestamp': new Date(log.timestamp).toLocaleString(),
      'Device': log.deviceId ? `Device ${log.deviceId}` : 'System',
      'Type': log.type,
      'Message': log.message,
      'Details': log.details ? JSON.stringify(log.details) : ''
    }));

    const logsSheet = XLSX.utils.json_to_sheet(logsData);
    XLSX.utils.book_append_sheet(workbook, logsSheet, 'Activity Logs');

    // Statistics Sheet
    const statsData = [
      { 'Metric': 'Total Devices', 'Value': data.summary.totalDevices },
      { 'Metric': 'Online Devices', 'Value': data.summary.onlineDevices },
      { 'Metric': 'Offline Devices', 'Value': data.summary.offlineDevices },
      { 'Metric': 'Average CPU Usage (%)', 'Value': data.summary.averageCPU },
      { 'Metric': 'Average Memory Usage (%)', 'Value': data.summary.averageMemory },
      { 'Metric': 'Total Activity Logs', 'Value': data.summary.totalLogs }
    ];

    // Add lab statistics
    Object.entries(data.summary.labs).forEach(([lab, count]) => {
      statsData.push({ 'Metric': `${lab} Devices`, 'Value': count });
    });

    const statsSheet = XLSX.utils.json_to_sheet(statsData);
    XLSX.utils.book_append_sheet(workbook, statsSheet, 'Statistics');

    // Generate and download file
    const excelBuffer = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
    const blob = new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    saveAs(blob, `LabMonitor_Report_${new Date().toISOString().split('T')[0]}.xlsx`);
  }

  // Export to PDF
  async exportToPDF(data) {
    const pdf = new jsPDF('p', 'mm', 'a4');
    const pageWidth = pdf.internal.pageSize.getWidth();
    const margin = 20;
    let yPosition = 20;

    // Title
    pdf.setFontSize(20);
    pdf.setFont('helvetica', 'bold');
    pdf.text('LabMonitor System Report', pageWidth / 2, yPosition, { align: 'center' });
    yPosition += 15;

    // Timestamp
    pdf.setFontSize(12);
    pdf.setFont('helvetica', 'normal');
    pdf.text(`Generated on: ${new Date().toLocaleString()}`, pageWidth / 2, yPosition, { align: 'center' });
    yPosition += 20;

    // Summary Section
    pdf.setFontSize(16);
    pdf.setFont('helvetica', 'bold');
    pdf.text('System Summary', margin, yPosition);
    yPosition += 10;

    pdf.setFontSize(10);
    pdf.setFont('helvetica', 'normal');
    pdf.text(`Total Devices: ${data.summary.totalDevices}`, margin, yPosition);
    yPosition += 6;
    pdf.text(`Online Devices: ${data.summary.onlineDevices}`, margin, yPosition);
    yPosition += 6;
    pdf.text(`Offline Devices: ${data.summary.offlineDevices}`, margin, yPosition);
    yPosition += 6;
    pdf.text(`Average CPU Usage: ${data.summary.averageCPU}%`, margin, yPosition);
    yPosition += 6;
    pdf.text(`Average Memory Usage: ${data.summary.averageMemory}%`, margin, yPosition);
    yPosition += 15;

    // Device List
    pdf.setFontSize(16);
    pdf.setFont('helvetica', 'bold');
    pdf.text('Device Details', margin, yPosition);
    yPosition += 10;

    pdf.setFontSize(8);
    pdf.setFont('helvetica', 'normal');

    // Table headers
    const headers = ['Name', 'IP', 'Status', 'CPU%', 'Memory%'];
    const colWidths = [50, 35, 25, 20, 25];
    let xPos = margin;

    headers.forEach((header, index) => {
      pdf.setFont('helvetica', 'bold');
      pdf.text(header, xPos, yPosition);
      xPos += colWidths[index];
    });

    yPosition += 5;

    // Device rows
    data.devices.slice(0, 20).forEach(device => { // Limit to 20 devices per page
      if (yPosition > 250) {
        pdf.addPage();
        yPosition = 20;
      }

      xPos = margin;
      pdf.setFont('helvetica', 'normal');
      pdf.text(device.name.substring(0, 20), xPos, yPosition);
      xPos += colWidths[0];
      pdf.text(device.ip, xPos, yPosition);
      xPos += colWidths[1];
      pdf.text(device.isOnline ? 'Online' : 'Offline', xPos, yPosition);
      xPos += colWidths[2];
      pdf.text(`${device.cpu || 0}%`, xPos, yPosition);
      xPos += colWidths[3];
      pdf.text(`${device.memory || 0}%`, xPos, yPosition);
      yPosition += 5;
    });

    // Generate and download file
    pdf.save(`LabMonitor_Report_${new Date().toISOString().split('T')[0]}.pdf`);
  }

  // Export to CSV
  async exportToCSV(data) {
    // Devices CSV
    const devicesHeaders = ['Device Name', 'IP Address', 'Lab', 'Status', 'CPU (%)', 'Memory (%)', 'Last Seen'];
    const devicesCSV = [
      devicesHeaders.join(','),
      ...data.devices.map(device => [
        `"${device.name}"`,
        device.ip,
        `"${device.lab || 'Unknown'}"`,
        device.isOnline ? 'Online' : 'Offline',
        device.cpu || 0,
        device.memory || 0,
        device.lastSeen ? new Date(device.lastSeen).toLocaleString() : 'Never'
      ].join(','))
    ].join('\n');

    const devicesBlob = new Blob([devicesCSV], { type: 'text/csv;charset=utf-8;' });
    saveAs(devicesBlob, `LabMonitor_Devices_${new Date().toISOString().split('T')[0]}.csv`);

    // Logs CSV
    const logsHeaders = ['Timestamp', 'Type', 'Message', 'Device'];
    const logsCSV = [
      logsHeaders.join(','),
      ...data.logs.map(log => [
        new Date(log.timestamp).toLocaleString(),
        log.type,
        `"${log.message}"`,
        log.deviceId ? `Device ${log.deviceId}` : 'System'
      ].join(','))
    ].join('\n');

    const logsBlob = new Blob([logsCSV], { type: 'text/csv;charset=utf-8;' });
    saveAs(logsBlob, `LabMonitor_Logs_${new Date().toISOString().split('T')[0]}.csv`);
  }

  // Export to JSON
  async exportToJSON(data) {
    const jsonBlob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    saveAs(jsonBlob, `LabMonitor_Report_${new Date().toISOString().split('T')[0]}.json`);
  }

  // Main export function
  async exportReport(type) {
    try {
      const data = await this.generateReportData();
      
      switch (type) {
        case this.reportTypes.EXCEL:
          await this.exportToExcel(data);
          break;
        case this.reportTypes.PDF:
          await this.exportToPDF(data);
          break;
        case this.reportTypes.CSV:
          await this.exportToCSV(data);
          break;
        case this.reportTypes.JSON:
          await this.exportToJSON(data);
          break;
        default:
          throw new Error(`Unsupported report type: ${type}`);
      }
      
      return { success: true, message: `Report exported successfully as ${type.toUpperCase()}` };
    } catch (error) {
      console.error('Export error:', error);
      return { success: false, message: `Failed to export report: ${error.message}` };
    }
  }
}

export default new ReportService(); 