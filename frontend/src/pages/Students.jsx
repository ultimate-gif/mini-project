import { useState } from 'react';
import { Button, Table, Container, Row, Col, Form, InputGroup, Badge } from 'react-bootstrap';
import { PlusCircle, Search, Edit as Pencil, Trash2, User, Filter } from 'react-feather';

const Students = () => {
  const [searchTerm, setSearchTerm] = useState('');
  
  // Sample data - replace with actual data from your backend
  const students = [
    { id: 1, name: 'John Doe', rollNumber: 'CS2023001', email: 'john@example.com', phone: '123-456-7890', status: 'active' },
    { id: 2, name: 'Jane Smith', rollNumber: 'CS2023002', email: 'jane@example.com', phone: '123-456-7891', status: 'active' },
    { id: 3, name: 'Robert Johnson', rollNumber: 'CS2023003', email: 'robert@example.com', phone: '123-456-7892', status: 'inactive' },
    { id: 4, name: 'Emily Davis', rollNumber: 'CS2023004', email: 'emily@example.com', phone: '123-456-7893', status: 'active' },
    { id: 5, name: 'Michael Brown', rollNumber: 'CS2023005', email: 'michael@example.com', phone: '123-456-7894', status: 'active' },
  ];

  const filteredStudents = students.filter(student => 
    student.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    student.rollNumber.toLowerCase().includes(searchTerm.toLowerCase()) ||
    student.email.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleEdit = (studentId) => {
    // Handle edit action
    console.log('Edit student:', studentId);
  };

  const handleDelete = (studentId) => {
    // Handle delete action
    if (window.confirm('Are you sure you want to delete this student?')) {
      console.log('Delete student:', studentId);
    }
  };

  return (
    <Container className="py-4">
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h1>Students</h1>
        <Button variant="primary">
          <PlusCircle size={20} className="me-2" />
          Add Student
        </Button>
      </div>

      <Card className="mb-4">
        <Card.Body>
          <Row className="g-3">
            <Col md={6}>
              <InputGroup>
                <InputGroup.Text><Search size={16} /></InputGroup.Text>
                <Form.Control
                  type="text"
                  placeholder="Search students..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </InputGroup>
            </Col>
            <Col md={3}>
              <Form.Select>
                <option>Filter by Status</option>
                <option value="active">Active</option>
                <option value="inactive">Inactive</option>
              </Form.Select>
            </Col>
            <Col md={3}>
              <Button variant="outline-secondary" className="w-100">
                <Filter size={16} className="me-2" />
                More Filters
              </Button>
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
                  <th>Student</th>
                  <th>Roll Number</th>
                  <th>Contact</th>
                  <th>Status</th>
                  <th className="text-end">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredStudents.length > 0 ? (
                  filteredStudents.map((student, index) => (
                    <tr key={student.id}>
                      <td>{index + 1}</td>
                      <td>
                        <div className="d-flex align-items-center">
                          <div className="avatar-sm bg-soft-primary rounded me-3">
                            <div className="avatar-title rounded-circle bg-soft-primary text-primary font-size-20">
                              <User size={18} />
                            </div>
                          </div>
                          <div>
                            <h5 className="font-size-15 mb-0">{student.name}</h5>
                            <p className="text-muted mb-0">{student.email}</p>
                          </div>
                        </div>
                      </td>
                      <td>{student.rollNumber}</td>
                      <td>{student.phone}</td>
                      <td>
                        <Badge bg={student.status === 'active' ? 'success' : 'secondary'} className="badge-soft">
                          {student.status.charAt(0).toUpperCase() + student.status.slice(1)}
                        </Badge>
                      </td>
                      <td className="text-end">
                        <Button 
                          variant="link" 
                          size="sm" 
                          className="text-primary p-1 me-2"
                          onClick={() => handleEdit(student.id)}
                        >
                          <Pencil size={16} />
                        </Button>
                        <Button 
                          variant="link" 
                          size="sm" 
                          className="text-danger p-1"
                          onClick={() => handleDelete(student.id)}
                        >
                          <Trash2 size={16} />
                        </Button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan="6" className="text-center py-4">
                      <div className="text-muted">No students found</div>
                    </td>
                  </tr>
                )}
              </tbody>
            </Table>
          </div>
        </Card.Body>
      </Card>
    </Container>
  );
};

export default Students;
