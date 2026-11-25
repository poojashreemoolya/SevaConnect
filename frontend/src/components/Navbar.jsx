
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'motion/react';
import { Menu, X } from 'lucide-react';

const navLinks = [
  ['Home', '/'],
  ['Explore Schemes', '/services'],
  ['About Us', '/#about'],
  ['Contact', '/#contact'],
];

const headerVariants = {
  hidden: { opacity: 0, y: -25 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.7,
      ease: 'easeOut',
    },
  },
};

function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <motion.header
      className="navbar"
      variants={headerVariants}
      initial="hidden"
      animate="visible"
    >
      <Link
        className="brand"
        to="/"
        onClick={() => setMenuOpen(false)}
      >
        <span className="brand-icon">S</span>
        <span>SevaConnect</span>
      </Link>

      <button
        className="menu-toggle"
        onClick={() => setMenuOpen(!menuOpen)}
        aria-label="Toggle navigation"
        aria-expanded={menuOpen}
      >
        {menuOpen ? <X size={25} /> : <Menu size={25} />}
      </button>

      <nav className={`nav-links ${menuOpen ? 'nav-open' : ''}`}>
        {navLinks.map(([label, path]) => (
          <Link
            key={label}
            to={path}
            onClick={() => setMenuOpen(false)}
          >
            {label}
          </Link>
        ))}
      </nav>
    </motion.header>
  );
}

export default Navbar;
