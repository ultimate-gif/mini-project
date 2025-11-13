import { Outlet, Link } from 'react-router-dom';
import { Container, Nav, Navbar, NavDropdown } from 'react-bootstrap';

const Layout = () => {
  return (
    <div className="d-flex flex-column min-vh-100">
      <Navbar bg="primary" variant="dark" expand="lg" className="mb-4">
        <Container>
          <Navbar.Brand as={Link} to="/">College Attendance</Navbar.Brand>
          <Navbar.Toggle aria-controls="basic-navbar-nav" />
          <Navbar.Collapse id="basic-navbar-nav">
            <Nav className="me-auto">
              <Nav.Link as={Link} to="/">Dashboard</Nav.Link>
              <Nav.Link as={Link} to="/students">Students</Nav.Link>
              <Nav.Link as={Link} to="/attendance">Attendance</Nav.Link>
            </Nav>
            <Nav>
              <NavDropdown title="Admin" id="basic-nav-dropdown">
                <NavDropdown.Item as={Link} to="/profile">Profile</NavDropdown.Item>
                <NavDropdown.Divider />
                <NavDropdown.Item href="/logout">Logout</NavDropdown.Item>
              </NavDropdown>
            </Nav>
          </Navbar.Collapse>
        </Container>
      </Navbar>

      <main className="flex-grow-1">
        <Container>
          <Outlet />
        </Container>
      </main>

      <footer className="bg-light py-3 mt-auto">
        <Container>
          <p className="text-center text-muted mb-0">
            &copy; {new Date().getFullYear()} College Attendance System
          </p>
        </Container>
      </footer>
    </div>
  );
};

export default Layout;
