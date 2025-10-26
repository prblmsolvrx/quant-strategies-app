// Comprehensive logging system for the frontend

type LogLevel = 'debug' | 'info' | 'warn' | 'error'

interface LogContext {
  userId?: string
  sessionId?: string
  path?: string
  action?: string
  [key: string]: any
}

class Logger {
  private isDevelopment = process.env.NODE_ENV === 'development'
  
  private formatMessage(level: LogLevel, message: string, context?: LogContext): string {
    const timestamp = new Date().toISOString()
    const contextStr = context ? ` ${JSON.stringify(context)}` : ''
    return `[${timestamp}] [${level.toUpperCase()}] ${message}${contextStr}`
  }

  private logToConsole(level: LogLevel, message: string, context?: LogContext) {
    const formattedMessage = this.formatMessage(level, message, context)
    
    switch (level) {
      case 'debug':
        if (this.isDevelopment) {
          console.debug(formattedMessage)
        }
        break
      case 'info':
        console.info(formattedMessage)
        break
      case 'warn':
        console.warn(formattedMessage)
        break
      case 'error':
        console.error(formattedMessage)
        break
    }
  }

  private async logToServer(level: LogLevel, message: string, context?: LogContext) {
    try {
      await fetch('/api/logs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ level, message, context, timestamp: new Date().toISOString() }),
      })
    } catch (error) {
      // Fallback to console if server logging fails
      console.error('Failed to log to server:', error)
    }
  }

  async log(level: LogLevel, message: string, context?: LogContext) {
    this.logToConsole(level, message, context)
    
    // Only send important logs to server
    if (level === 'warn' || level === 'error') {
      await this.logToServer(level, message, context)
    }
  }

  debug(message: string, context?: LogContext) {
    return this.log('debug', message, context)
  }

  info(message: string, context?: LogContext) {
    return this.log('info', message, context)
  }

  warn(message: string, context?: LogContext) {
    return this.log('warn', message, context)
  }

  error(message: string, context?: LogContext) {
    return this.log('error', message, context)
  }
}

export const logger = new Logger()

// Performance monitoring
export class PerformanceMonitor {
  private timers: Map<string, number> = new Map()

  start(label: string) {
    this.timers.set(label, performance.now())
  }

  end(label: string): number {
    const startTime = this.timers.get(label)
    if (!startTime) {
      logger.warn(`No timer found for label: ${label}`)
      return 0
    }
    
    const duration = performance.now() - startTime
    this.timers.delete(label)
    
    logger.debug(`Performance: ${label}`, { duration, label })
    return duration
  }
}

export const performanceMonitor = new PerformanceMonitor()

