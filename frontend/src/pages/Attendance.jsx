import { useState } from 'react';
import { Container, Row, Col, Card, Form, Button, Table, Badge, InputGroup } from 'react-bootstrap';
import { Calendar, Search, Filter, Save, Download } from 'react-feather';

const Attendance = () => {
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [searchTerm, setSearchTerm] = useState('');
  const [attendance, setAttendance] = useState({});

  // Sample data - replace with actual data from your backend
  const students = [
    { id: 1, name: 'John Doe', rollNumber: 'CS2023001' },
    { id: 2, name: 'Jane Smith', rollNumber: 'CS2023002' },
    { id: 3, name: 'Robert Johnson', rollNumber: 'CS2023003' },
    { id: 4, name: 'Emily Davis', rollNumber: 'CS2023004' },
    { id: 5, name: 'Michael Brown', rollNumber: 'CS2023005' },
  ];

  const handleStatusChange = (studentId, status) => {
    setAttendance(prev => ({
      ...prev,
      [studentId]: status
    }));
  };

  const handleSaveAttendance = () => {
    // Save attendance to backend
    console.log('Saving attendance:', attendance);
    alert('Attendance saved successfully!');
  };

  const filteredStudents = students.filter(student => 
    student.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    student.rollNumber.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStatusBadge = (status) => {
    const statusMap = {
      present: { variant: 'success', label: 'Present' },
      absent: { variant: 'danger', label: 'Absent' },
      late: { variant: 'warning', label: 'Late' },
      excused: { variant: 'info', label: 'Excused' }
    };
    
    const statusInfo = statusMap[status] || { variant: 'secondary', label: 'Not Marked' };
    
    return (
      <Badge bg={statusInfo.variant} className="badge-soft">
        {statusInfo.label}
      </Badge>
    );
  };

  return (
    <Container className="py-4">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1>Attendance</h1>
        <div>
          <Button variant="outline-primary" className="me-2">
            <Download size={16} className="me-2" />
            Export
          </Button>
          <Button variant="primary" onClick={handleSaveAttendance}>
            <Save size={16} className="me-2" />
            Save Attendance
          </Button>
        </div>
      </div>

      <Card className="mb-4">
        <Card.Body>
          <Row className="g-3">
            <Col md={4}>
              <Form.Group>
                <Form.Label>Select Date</Form.Label>
                <InputGroup>
                  <InputGroup.Text><Calendar size={16} /></InputGroup.Text>
                  <Form.Control
                    type="date"
                    value={date}
                    onChange={(e) => setDate(e.target.value)}
                  />
                </InputGroup>
              </Form.Group>
            </Col>
            <Col md={4}>
              <Form.Group>
                <Form.Label>Search Students</Form.Label>
                <InputGroup>
                  <InputGroup.Text><Search size={16} /></InputGroup.Text>
                  <Form.Control
                    type="text"
                    placeholder="Search by name or roll number..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                  />
                </InputGroup>
              </Form.Group>
            </Col>
            <Col md={4}>
              <Form.Group>
                <Form.Label>Filter by Class</Form.Label>
                <Form.Select>
                  <option value="">All Classes</option>
                  <option value="CS101">CS101 - Introduction to Programming</option>
                  <option value="MATH201">MATH201 - Discrete Mathematics</option>
                  <option value="PHYS101">PHYS101 - Physics</option>
                </Form.Select>
              </Form.Group>
            </Col>
          </Row>
        </Card.Body>
      </Card>

      <Card>
        <Card.Body className="p-0">
          <div className="table-responsive">
            <Table hover className="mb-0">
              <thead className="table-light">
                <tr>
                  <th>#</th>
                  <th>Student Name</th>
                  <th>Roll Number</th>
                  <th>Status</th>
                  <th>Remarks</th>
                </tr>
              </thead>
              <tbody>
                {filteredStudents.length > 0 ? (
                  filteredStudents.map((student, index) => (
                    <tr key={student.id}>
                      <td>{index + 1}</td>
                      <td>{student.name}</td>
                      <td>{student.rollNumber}</td>
                      <td>
                        <div className="btn-group btn-group-sm" role="group">
                          {['present', 'absent', 'late', 'excused'].map(status => (
                            <Button
                              key={status}
                              variant={attendance[student.id] === status ? 'primary' : 'outline-secondary'}
                              size="sm"
                              className="text-capitalize"
                              onClick={() => handleStatusChange(student.id, status)}
                            >
                              {status}
                            </Button>
                          ))}
                        </div>
                      </td>
                      <td>
                        <Form.Control 
                          type="text" 
                          size="sm" 
                          placeholder="Add remarks..."
                          onChange={(e) => {
                            // Handle remarks change if needed
                          }}
                        />
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan="5" className="text-center py-4">
                      <div className="text-muted">No students found</div>
                    </td>
                  </tr>
                )}
              </tbody>
            </Table>
          </div>
        </Card.Body>
      </Card>

      <div className="d-flex justify-content-between mt-3">
        <div className="text-muted">
          Showing {filteredStudents.length} of {students.length} students
        </div>
        <div>
          <Button variant="outline-secondary" size="sm" className="me-2">
            Previous
          </Button>
          <Button variant="primary" size="sm">
            Next
          </Button>
        </div>
      </div>
    </Container>
  );
};

export default Attendance;
