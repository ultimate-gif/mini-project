import { Button, Container, Row, Col } from 'react-bootstrap';
import { Link } from 'react-router-dom';

const NotFound = () => {
  return (
    <Container className="d-flex align-items-center justify-content-center" style={{ minHeight: '80vh' }}>
      <Row className="justify-content-center">
        <Col md={8} className="text-center">
          <div className="display-1 text-primary fw-bold">404</div>
          <h2 className="mb-4">Oops! Page Not Found</h2>
          <p className="lead text-muted mb-4">
            The page you are looking for might have been removed, had its name changed, or is temporarily unavailable.
          </p>
          <Button as={Link} to="/" variant="primary" size="lg">
            Return to Dashboard
          </Button>
        </Col>
      </Row>
    </Container>
  );
};

export default NotFound;
