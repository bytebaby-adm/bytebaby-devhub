# Bytebaby Optical Toolkit

A vendor-agnostic optical analytics platform for DWDM/OTN network engineers.

## Vision

Empower optical transport engineers with data-driven insights into network performance, enabling proactive maintenance and optimization of fiber optic infrastructure.

## Supported Use Cases

- **Performance Monitoring Analysis**: Process 15-minute PM data from optical line systems
- **Span Health Assessment**: Evaluate OSNR margins, BER trends, and power budgets
- **Lightpath Optimization**: Analyze end-to-end lightpath performance across multiple spans
- **Anomaly Detection**: Identify degradation patterns and potential failure points
- **Network Topology Integration**: Correlate PM data with physical network layout

## How to Run in Codespaces

1. **Install Dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Start the Server**:
   ```bash
   python main.py
   ```

3. **Access the Application**:
   - Web Interface: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## API Examples

### Upload PM Data
```bash
curl -X POST "http://localhost:8000/api/upload" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@sample_pm.csv"
```

### Run Analytics
```bash
curl -X POST "http://localhost:8000/api/analyze" \
     -H "accept: application/json" \
     -d "pm_filename=sample_pm.csv&topology_filename=topology.json"
```

### Generate Report
```bash
curl -X GET "http://localhost:8000/api/summary" \
     -H "accept: application/json"
```

## Roadmap

### Phase 2: Enhanced Analytics
- Fiber sensing integration
- PCS (Polarization Control System) telemetry
- Machine learning-based anomaly prediction

### Phase 3: Advanced Features
- Real-time streaming analytics
- Predictive maintenance algorithms
- Multi-vendor correlation analysis

### Phase 4: Enterprise Scale
- Distributed processing for large networks
- Integration with network management systems
- Automated report generation and alerting

## Architecture

- **Backend**: FastAPI with Pydantic schemas
- **Data Processing**: Pandas for PM data manipulation
- **Topology**: NetworkX for graph-based network representation
- **Frontend**: Bootstrap-based web interface
- **Analytics**: Rule-based engine with extensible architecture

## Contributing

This is a Phase-1 MVP. Contributions welcome for:
- Additional PM data formats
- Enhanced anomaly detection algorithms
- Frontend improvements
- Documentation enhancements