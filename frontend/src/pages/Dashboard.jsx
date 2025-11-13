import { Card, Container, Row, Col } from 'react-bootstrap';

const Dashboard = () => {
  // Sample data - replace with actual data from your backend
  const stats = [
    { title: 'Total Students', value: '1,254', icon: '👥', color: 'primary' },
    { title: 'Attendance Today', value: '87%', icon: '✅', color: 'success' },
    { title: 'Pending Requests', value: '12', icon: '⏳', color: 'warning' },
    { title: 'Active Classes', value: '8', icon: '🏫', color: 'info' },
  ];

  return (
    <Container className="py-4">
      <h1 className="mb-4">Dashboard</h1>
      
      {/* Stats Cards */}
      <Row className="mb-4">
        {stats.map((stat, index) => (
          <Col key={index} md={6} lg={3} className="mb-3">
            <Card className={`border-0 bg-${stat.color} bg-opacity-10`}>
              <Card.Body className="d-flex align-items-center">
                <div className="display-4 me-3">{stat.icon}</div>
                <div>
                  <h6 className="text-muted mb-0">{stat.title}</h6>
                  <h3 className="mb-0">{stat.value}</h3>
                </div>
              </Card.Body>
            </Card>
          </Col>
        ))}
      </Row>

      {/* Recent Activity */}
      <Card className="mb-4">
        <Card.Header as="h5">Recent Activity</Card.Header>
        <Card.Body>
          <div className="list-group list-group-flush">
            {[1, 2, 3, 4, 5].map((item) => (
              <div key={item} className="list-group-item border-0 px-0 py-2">
                <div className="d-flex w-100 justify-content-between">
                  <h6 className="mb-1">Attendance marked for Class {item}</h6>
                  <small className="text-muted">{item} hour{item !== 1 ? 's' : ''} ago</small>
                </div>
                <p className="mb-1">CS10{item} - {['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'][item-1]} 10:00 AM</p>
              </div>
            ))}
          </div>
        </Card.Body>
      </Card>

      <Row>
        <Col md={6} className="mb-4">
          <Card>
            <Card.Header as="h5">Attendance Overview</Card.Header>
            <Card.Body>
              <div className="text-center py-4">
                <p className="text-muted">Attendance chart will be displayed here</p>
                <div className="bg-light p-5 rounded">
                  <span className="text-muted">📊 Chart Component</span>
                </div>
              </div>
            </Card.Body>
          </Card>
        </Col>
        <Col md={6}>
          <Card>
            <Card.Header as="h5">Upcoming Classes</Card.Header>
            <Card.Body>
              <div className="list-group list-group-flush">
                {[1, 2, 3].map((item) => (
                  <div key={item} className="list-group-item border-0 px-0 py-2">
                    <div className="d-flex w-100 justify-content-between">
                      <h6 className="mb-1">CS10{item} - Computer Science {item}01</h6>
                      <span className="badge bg-primary">{['Mon', 'Wed', 'Fri'][item-1]} 10:00 AM</span>
                    </div>
                    <p className="mb-0 text-muted">Room: A-10{item}</p>
                  </div>
                ))}
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default Dashboard;
