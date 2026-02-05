/**
 * Movie Magic - Enhanced JavaScript
 * Payment formatting, animations, and interactive effects
 */

document.addEventListener('DOMContentLoaded', function () {
  // ===== PAYMENT MODAL: Card Number Formatting (e.g. 4242 4242 4242 4242)
  const cardNumber = document.getElementById('card-number');
  if (cardNumber) {
    cardNumber.addEventListener('input', function (e) {
      let v = e.target.value.replace(/\D/g, '').slice(0, 16);
      e.target.value = v.replace(/(.{4})/g, '$1 ').trim();
    });
    
    cardNumber.addEventListener('focus', function() {
      this.style.transform = 'translateY(-2px)';
      this.style.boxShadow = '0 0 0 4px rgba(212, 175, 55, 0.2), 0 0 30px rgba(212, 175, 55, 0.15)';
    });
    
    cardNumber.addEventListener('blur', function() {
      this.style.transform = '';
      this.style.boxShadow = '';
    });
  }

  // ===== PAYMENT MODAL: Expiry MM/YY Formatting
  const cardExpiry = document.getElementById('card-expiry');
  if (cardExpiry) {
    cardExpiry.addEventListener('input', function (e) {
      let v = e.target.value.replace(/\D/g, '');
      if (v.length >= 2) {
        v = v.slice(0, 2) + '/' + v.slice(2, 4);
      }
      e.target.value = v;
    });
    
    cardExpiry.addEventListener('focus', function() {
      this.style.transform = 'translateY(-2px)';
      this.style.boxShadow = '0 0 0 4px rgba(212, 175, 55, 0.2), 0 0 30px rgba(212, 175, 55, 0.15)';
    });
    
    cardExpiry.addEventListener('blur', function() {
      this.style.transform = '';
      this.style.boxShadow = '';
    });
  }

  // ===== PAYMENT MODAL: CVV Numbers Only
  const cardCvv = document.getElementById('card-cvv');
  if (cardCvv) {
    cardCvv.addEventListener('input', function (e) {
      e.target.value = e.target.value.replace(/\D/g, '').slice(0, 4);
    });
    
    cardCvv.addEventListener('focus', function() {
      this.style.transform = 'translateY(-2px)';
      this.style.boxShadow = '0 0 0 4px rgba(212, 175, 55, 0.2), 0 0 30px rgba(212, 175, 55, 0.15)';
    });
    
    cardCvv.addEventListener('blur', function() {
      this.style.transform = '';
      this.style.boxShadow = '';
    });
  }

  // ===== PAYMENT MODAL: Name on Card
  const cardName = document.getElementById('card-name');
  if (cardName) {
    cardName.addEventListener('focus', function() {
      this.style.transform = 'translateY(-2px)';
      this.style.boxShadow = '0 0 0 4px rgba(212, 175, 55, 0.2), 0 0 30px rgba(212, 175, 55, 0.15)';
    });
    
    cardName.addEventListener('blur', function() {
      this.style.transform = '';
      this.style.boxShadow = '';
    });
  }

  // ===== Auto-dismiss alerts after 5s
  document.querySelectorAll('.alert-dismissible').forEach(function (alert) {
    setTimeout(function () {
      try {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
        bsAlert.close();
      } catch (e) {
        // Fallback if Bootstrap Alert not available
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 300);
      }
    }, 5000);
  });

  // ===== Scroll-triggered animations
  const observerOptions = { 
    threshold: 0.1, 
    rootMargin: '0px 0px -50px 0px' 
  };
  
  const observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry, index) {
      if (entry.isIntersecting) {
        setTimeout(() => {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'translateY(0)';
        }, index * 50);
      }
    });
  }, observerOptions);

  // Apply scroll animations to all animate-in elements
  document.querySelectorAll('.animate-in').forEach(function (el) {
    el.style.opacity = '0';
    el.style.transform = 'translateY(30px)';
    el.style.transition = 'opacity 0.6s cubic-bezier(0.22, 1, 0.36, 1), transform 0.6s cubic-bezier(0.22, 1, 0.36, 1)';
    observer.observe(el);
  });

  // ===== Payment Modal: Show animation when opened
  const paymentModal = document.getElementById('paymentModal');
  if (paymentModal) {
    paymentModal.addEventListener('show.bs.modal', function () {
      const modalContent = this.querySelector('.modal-content');
      modalContent.style.animation = 'fadeInScale 0.3s cubic-bezier(0.22, 1, 0.36, 1)';
    });
  }

  // ===== Button hover effects
  document.querySelectorAll('.btn-cinema').forEach(function(btn) {
    btn.addEventListener('mouseenter', function() {
      this.style.transform = 'translateY(-3px)';
    });
    
    btn.addEventListener('mouseleave', function() {
      if (!this.disabled) {
        this.style.transform = '';
      }
    });
  });

  // ===== Card hover effects enhancement
  document.querySelectorAll('.cinema-card').forEach(function(card) {
    card.addEventListener('mouseenter', function() {
      this.style.transition = 'all 0.4s cubic-bezier(0.22, 1, 0.36, 1)';
    });
  });

  // ===== Form input focus animations
  document.querySelectorAll('.form-control').forEach(function(input) {
    input.addEventListener('focus', function() {
      this.parentElement.style.transform = 'scale(1.01)';
    });
    
    input.addEventListener('blur', function() {
      this.parentElement.style.transform = '';
    });
  });

  // ===== Smooth page transitions
  document.querySelectorAll('a[href^="/"]').forEach(function(link) {
    link.addEventListener('click', function(e) {
      if (this.getAttribute('href').startsWith('/') && !this.getAttribute('href').startsWith('//')) {
        // Add fade out effect (optional)
        document.body.style.opacity = '0.95';
        setTimeout(() => {
          document.body.style.opacity = '1';
        }, 100);
      }
    });
  });

  // ===== Add ripple effect to buttons
  document.querySelectorAll('.btn-cinema').forEach(function(btn) {
    btn.addEventListener('click', function(e) {
      const ripple = document.createElement('span');
      const rect = this.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      const x = e.clientX - rect.left - size / 2;
      const y = e.clientY - rect.top - size / 2;
      
      ripple.style.width = ripple.style.height = size + 'px';
      ripple.style.left = x + 'px';
      ripple.style.top = y + 'px';
      ripple.style.position = 'absolute';
      ripple.style.borderRadius = '50%';
      ripple.style.background = 'rgba(255, 255, 255, 0.3)';
      ripple.style.transform = 'scale(0)';
      ripple.style.animation = 'ripple 0.6s ease-out';
      ripple.style.pointerEvents = 'none';
      
      this.style.position = 'relative';
      this.style.overflow = 'hidden';
      this.appendChild(ripple);
      
      setTimeout(() => ripple.remove(), 600);
    });
  });

  // Add ripple animation to CSS dynamically
  if (!document.getElementById('ripple-style')) {
    const style = document.createElement('style');
    style.id = 'ripple-style';
    style.textContent = `
      @keyframes ripple {
        to {
          transform: scale(4);
          opacity: 0;
        }
      }
    `;
    document.head.appendChild(style);
  }
});
