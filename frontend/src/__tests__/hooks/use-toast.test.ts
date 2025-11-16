/**
 * Tests for useToast hook
 */
import { renderHook, act } from '@testing-library/react'
import { useToast, toast } from '@/hooks/use-toast'

describe('useToast', () => {
  it('should add a toast', () => {
    const { result } = renderHook(() => useToast())

    act(() => {
      toast({
        title: 'Test Toast',
        description: 'This is a test',
      })
    })

    expect(result.current.toasts).toHaveLength(1)
    expect(result.current.toasts[0].title).toBe('Test Toast')
  })

  it('should dismiss a toast', () => {
    const { result } = renderHook(() => useToast())

    let toastId: string

    act(() => {
      const { id } = toast({
        title: 'Test Toast',
        description: 'This will be dismissed',
      })
      toastId = id
    })

    expect(result.current.toasts).toHaveLength(1)

    act(() => {
      result.current.dismiss(toastId)
    })

    // Toast should be marked as closed but still in array temporarily
    expect(result.current.toasts[0].open).toBe(false)
  })

  it('should limit toast count to 3', () => {
    const { result } = renderHook(() => useToast())

    act(() => {
      toast({ title: 'Toast 1' })
      toast({ title: 'Toast 2' })
      toast({ title: 'Toast 3' })
      toast({ title: 'Toast 4' })
    })

    // Should only have 3 toasts (the limit)
    expect(result.current.toasts).toHaveLength(3)
    expect(result.current.toasts[0].title).toBe('Toast 4') // Newest first
  })

  it('should support different variants', () => {
    const { result } = renderHook(() => useToast())

    act(() => {
      toast({
        title: 'Success Toast',
        variant: 'success',
      })
    })

    expect(result.current.toasts[0].variant).toBe('success')

    act(() => {
      toast({
        title: 'Error Toast',
        variant: 'destructive',
      })
    })

    expect(result.current.toasts[0].variant).toBe('destructive')
  })
})
